# Clockify to Notion Sync

Automatically syncs time-off requests from Clockify to a Notion calendar database.

## Features

- Fetches all time-off requests from Clockify workspace
- Syncs approved and pending requests to Notion
- Runs daily via GitHub Actions (6:00 AM UTC)
- Supports manual trigger
- Deduplicates entries using Clockify ID
- Updates existing entries when status changes

## Setup

### 1. Notion Database

Create a Notion database with these properties:

| Property | Type | Description |
|----------|------|-------------|
| Title | Title | Auto-generated: "{Person} - Urlaub" |
| Person | Text | Employee name |
| Email | Email | Employee email |
| Date | Date | Time-off period (start and end) |
| Status | Select | APPROVED, PENDING, REJECTED |
| Days | Number | Duration in days |
| Half Day | Checkbox | Is it a half day? |
| Half Day Period | Select | FIRST_HALF, SECOND_HALF |
| Policy | Select | Time-off policy name |
| Note | Text | Optional note |
| Clockify ID | Text | Unique ID for sync |

### 2. API Keys

Create a Notion integration at https://www.notion.so/my-integrations and connect it to your database.

Get your Clockify API key from https://clockify.me/user/settings

### 3. GitHub Secrets

Add these secrets to the repository (Settings → Secrets → Actions):

- `CLOCKIFY_API_KEY` - Your Clockify API key
- `CLOCKIFY_WORKSPACE_ID` - Your Clockify workspace ID
- `NOTION_API_KEY` - Your Notion integration token
- `NOTION_DATABASE_ID` - Your Notion database ID (from the URL)

## Usage

### Automatic

The sync runs automatically every day at 6:00 AM UTC.

### Manual

1. Go to Actions tab
2. Select "Sync Clockify to Notion"
3. Click "Run workflow"

### Local

```bash
export CLOCKIFY_API_KEY="your-key"
export CLOCKIFY_WORKSPACE_ID="your-workspace-id"
export NOTION_API_KEY="your-notion-key"
export NOTION_DATABASE_ID="your-database-id"

python clockify_time_off.py
```

## Output

```json
{
  "success": true,
  "totalCount": 41,
  "notionCount": 39,
  "existingInNotion": 39,
  "created": 0,
  "updated": 39,
  "errors": null
}
```

## License

MIT
