import requests
import os
import json
from datetime import datetime, timedelta

# Support both GitHub Actions (env vars) and Zapier (input_data)
def get_config(key, env_var, default=None):
    """Get config from env var first, then input_data, then default"""
    if os.environ.get(env_var):
        return os.environ.get(env_var)
    try:
        return input_data.get(key, default)
    except NameError:
        return default

api_key = get_config('api_key', 'CLOCKIFY_API_KEY')
workspace_id = get_config('workspace_id', 'CLOCKIFY_WORKSPACE_ID')
notion_api_key = get_config('notion_api_key', 'NOTION_API_KEY')
notion_database_id = get_config('notion_database_id', 'NOTION_DATABASE_ID')

def parse_clockify_date(date_str):
    """Parse Clockify ISO date and return date only (YYYY-MM-DD)"""
    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    # Clockify uses 23:00 UTC for start (which is midnight in Europe/Berlin)
    # Add 1 hour to get the actual date
    dt = dt + timedelta(hours=1)
    return dt.strftime('%Y-%m-%d')

def format_for_notion(request):
    """Transform a Clockify time-off request into Notion-compatible format"""
    period = request.get('timeOffPeriod', {}).get('period', {})
    status = request.get('status', {})

    # Parse dates - Clockify stores dates in UTC, adjust for local date
    start_date = parse_clockify_date(period.get('start', ''))
    end_date = parse_clockify_date(period.get('end', ''))

    return {
        'clockify_id': request.get('id'),
        'title': f"{request.get('userName')} - Time Off",
        'person': request.get('userName'),
        'email': request.get('userEmail'),
        'date': {
            'start': start_date,
            'end': end_date
        },
        'status': status.get('statusType'),
        'days': request.get('balanceDiff'),
        'half_day': request.get('timeOffPeriod', {}).get('halfDay', False),
        'half_day_period': request.get('timeOffPeriod', {}).get('halfDayPeriod'),
        'policy': request.get('policyName'),
        'note': request.get('note')
    }

def get_existing_notion_entries(notion_key, database_id):
    """Fetch all existing entries from Notion database and return dict by clockify_id"""
    headers = {
        "Authorization": f"Bearer {notion_key}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    existing = {}
    has_more = True
    start_cursor = None

    while has_more:
        payload = {"page_size": 100}
        if start_cursor:
            payload["start_cursor"] = start_cursor

        resp = requests.post(
            f"https://api.notion.com/v1/databases/{database_id}/query",
            headers=headers,
            json=payload
        )

        if resp.status_code != 200:
            break

        data = resp.json()
        for page in data.get('results', []):
            props = page.get('properties', {})
            clockify_id_prop = props.get('Clockify ID', {}).get('rich_text', [])
            if clockify_id_prop:
                cid = clockify_id_prop[0].get('plain_text', '')
                if cid:
                    existing[cid] = page['id']

        has_more = data.get('has_more', False)
        start_cursor = data.get('next_cursor')

    return existing

def create_notion_page(notion_key, database_id, entry):
    """Create a new page in Notion database"""
    headers = {
        "Authorization": f"Bearer {notion_key}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    properties = {
        "Title": {"title": [{"text": {"content": entry['title']}}]},
        "Person": {"rich_text": [{"text": {"content": entry['person'] or ""}}]},
        "Email": {"email": entry['email']},
        "Date": {"date": {"start": entry['date']['start'], "end": entry['date']['end']}},
        "Status": {"select": {"name": entry['status']}},
        "Days": {"number": entry['days']},
        "Half Day": {"checkbox": entry['half_day']},
        "Policy": {"select": {"name": entry['policy']}},
        "Clockify ID": {"rich_text": [{"text": {"content": entry['clockify_id']}}]}
    }

    # Only add Half Day Period if it's a half day
    if entry['half_day'] and entry['half_day_period'] and entry['half_day_period'] != 'NOT_DEFINED':
        properties["Half Day Period"] = {"select": {"name": entry['half_day_period']}}

    # Only add Note if present
    if entry['note']:
        properties["Note"] = {"rich_text": [{"text": {"content": entry['note']}}]}

    payload = {
        "parent": {"database_id": database_id},
        "properties": properties
    }

    resp = requests.post(
        "https://api.notion.com/v1/pages",
        headers=headers,
        json=payload
    )

    return resp.status_code == 200, resp.text

def update_notion_page(notion_key, page_id, entry):
    """Update an existing Notion page"""
    headers = {
        "Authorization": f"Bearer {notion_key}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    properties = {
        "Title": {"title": [{"text": {"content": entry['title']}}]},
        "Person": {"rich_text": [{"text": {"content": entry['person'] or ""}}]},
        "Email": {"email": entry['email']},
        "Date": {"date": {"start": entry['date']['start'], "end": entry['date']['end']}},
        "Status": {"select": {"name": entry['status']}},
        "Days": {"number": entry['days']},
        "Half Day": {"checkbox": entry['half_day']},
        "Policy": {"select": {"name": entry['policy']}}
    }

    if entry['half_day'] and entry['half_day_period'] and entry['half_day_period'] != 'NOT_DEFINED':
        properties["Half Day Period"] = {"select": {"name": entry['half_day_period']}}

    if entry['note']:
        properties["Note"] = {"rich_text": [{"text": {"content": entry['note']}}]}

    resp = requests.patch(
        f"https://api.notion.com/v1/pages/{page_id}",
        headers=headers,
        json={"properties": properties}
    )

    return resp.status_code == 200, resp.text

# Debug: Check if inputs are received
if not api_key:
    output = {"success": False, "error": "API key is missing from input_data"}
elif not workspace_id:
    output = {"success": False, "error": "Workspace ID is missing from input_data"}
else:
    headers = {
        "X-Api-Key": api_key,
        "Content-Type": "application/json"
    }

    # Step 1: Fetch all users in the workspace
    users_url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/users"
    users_response = requests.get(users_url, headers=headers)

    if users_response.status_code != 200:
        output = {
            "success": False,
            "error": f"Failed to fetch users: {users_response.text}",
            "status_code": users_response.status_code
        }
    else:
        users = users_response.json()
        user_ids = [user['id'] for user in users]
        user_names = [user['name'] for user in users]

        # Step 2: Wide date range to get all past and future requests
        start = "2020-01-01T00:00:00.000Z"
        end = "2030-12-31T23:59:59.999Z"

        # Step 3: Fetch ALL time-off requests for ALL users with ALL statuses
        # Note: Using pto.api.clockify.me for time-off endpoints
        time_off_url = f"https://pto.api.clockify.me/v1/workspaces/{workspace_id}/requests"

        request_body = {
            "start": start,
            "end": end,
            "statuses": ["ALL"],
            "users": user_ids
        }

        response = requests.post(time_off_url, headers=headers, json=request_body)

        if response.status_code == 200:
            time_off_requests = response.json()
            raw_requests = time_off_requests.get('requests', [])

            # Filter to only APPROVED and PENDING, then format for Notion
            notion_entries = []
            for req in raw_requests:
                status_type = req.get('status', {}).get('statusType')
                if status_type in ['APPROVED', 'PENDING']:
                    notion_entries.append(format_for_notion(req))

            # Sync to Notion
            existing_entries = get_existing_notion_entries(notion_api_key, notion_database_id)
            created = 0
            updated = 0
            errors = []

            for entry in notion_entries:
                cid = entry['clockify_id']
                if cid in existing_entries:
                    # Update existing entry
                    success, msg = update_notion_page(notion_api_key, existing_entries[cid], entry)
                    if success:
                        updated += 1
                    else:
                        errors.append(f"Update failed for {cid}: {msg}")
                else:
                    # Create new entry
                    success, msg = create_notion_page(notion_api_key, notion_database_id, entry)
                    if success:
                        created += 1
                    else:
                        errors.append(f"Create failed for {cid}: {msg}")

            output = {
                "success": True,
                "totalCount": len(raw_requests),
                "notionCount": len(notion_entries),
                "existingInNotion": len(existing_entries),
                "created": created,
                "updated": updated,
                "errors": errors if errors else None
            }
        else:
            output = {
                "success": False,
                "error": response.text,
                "status_code": response.status_code,
                "debug": {
                    "userCount": len(users),
                    "userIds": ", ".join(user_ids)
                }
            }

# Print output for GitHub Actions logs
if __name__ == "__main__" or os.environ.get('GITHUB_ACTIONS'):
    print(json.dumps(output, indent=2))
