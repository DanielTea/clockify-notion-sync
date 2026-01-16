# Clockify to Notion Sync

Automatically sync time-off/vacation requests from [Clockify](https://clockify.me) to a [Notion](https://notion.so) calendar database.

## Why?

Clockify has great time-off tracking, but the calendar view is limited. Notion offers flexible calendar views that can be shared with your team. This tool bridges the gap by automatically syncing approved and pending time-off requests to Notion.

## Features

- Syncs all approved and pending time-off requests
- Automatically updates existing entries when status changes
- Deduplicates entries using Clockify ID
- Runs daily via GitHub Actions (configurable)
- Manual trigger support
- Works with Zapier (optional)

## Quick Start

### 1. Fork this repository

Click the "Fork" button to create your own copy.

### 2. Create a Notion Database

Create a new database in Notion with these properties:

| Property | Type | Required |
|----------|------|----------|
| Title | Title | Yes |
| Person | Text | Yes |
| Email | Email | Yes |
| Date | Date | Yes |
| Status | Select | Yes |
| Days | Number | Yes |
| Half Day | Checkbox | Yes |
| Half Day Period | Select | No |
| Policy | Select | Yes |
| Note | Text | No |
| Clockify ID | Text | Yes |

**Status options:** `APPROVED`, `PENDING`, `REJECTED`

**Half Day Period options:** `FIRST_HALF`, `SECOND_HALF`

### 3. Create a Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Click "New integration"
3. Name it (e.g., "Clockify Sync")
4. Select your workspace
5. Copy the "Internal Integration Token"
6. Go to your database in Notion
7. Click "..." → "Connect to" → Select your integration

### 4. Get Your Clockify API Key

1. Go to [Clockify Settings](https://clockify.me/user/settings)
2. Scroll to "API" section
3. Click "Generate" to create an API key
4. Copy the key

### 5. Find Your IDs

**Clockify Workspace ID:**
- Go to Clockify → Settings → Workspace
- The ID is in the URL: `clockify.me/workspaces/YOUR_WORKSPACE_ID/settings`

**Notion Database ID:**
- Open your database in Notion
- The ID is in the URL: `notion.so/YOUR_DATABASE_ID?v=...`
- It's the 32-character string before the `?`

### 6. Configure GitHub Secrets

Go to your forked repo → Settings → Secrets and variables → Actions → New repository secret

Add these secrets:

| Secret Name | Value |
|-------------|-------|
| `CLOCKIFY_API_KEY` | Your Clockify API key |
| `CLOCKIFY_WORKSPACE_ID` | Your Clockify workspace ID |
| `NOTION_API_KEY` | Your Notion integration token |
| `NOTION_DATABASE_ID` | Your Notion database ID |

### 7. Enable GitHub Actions

Go to Actions tab → Click "I understand my workflows, go ahead and enable them"

The sync will now run daily at 6:00 AM UTC. You can also trigger it manually from the Actions tab.

## Configuration

### Change Schedule

Edit `.github/workflows/sync.yml` and modify the cron expression:

```yaml
schedule:
  - cron: '0 6 * * *'  # 6:00 AM UTC daily
```

Common schedules:
- `'0 */6 * * *'` - Every 6 hours
- `'0 8 * * 1-5'` - Weekdays at 8 AM UTC
- `'0 0 * * 0'` - Weekly on Sunday

### Local Development

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/clockify-notion-sync.git
cd clockify-notion-sync

# Set environment variables
export CLOCKIFY_API_KEY="your-key"
export CLOCKIFY_WORKSPACE_ID="your-workspace-id"
export NOTION_API_KEY="your-notion-key"
export NOTION_DATABASE_ID="your-database-id"

# Run
python clockify_time_off.py
```

### Using with Zapier

The script also supports Zapier's `input_data` object. Set up a Zapier Python step with:

```python
input_data = {
    'api_key': 'your-clockify-key',
    'workspace_id': 'your-workspace-id',
    'notion_api_key': 'your-notion-key',
    'notion_database_id': 'your-database-id'
}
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

| Field | Description |
|-------|-------------|
| `totalCount` | Total requests from Clockify |
| `notionCount` | Requests synced (approved + pending) |
| `existingInNotion` | Entries already in Notion |
| `created` | New entries created |
| `updated` | Existing entries updated |

## Troubleshooting

### "API key is missing"
Make sure your GitHub secrets are set correctly. Secret names are case-sensitive.

### "Failed to fetch users"
Your Clockify API key may be invalid or doesn't have workspace access.

### Notion entries not appearing
1. Check that your integration is connected to the database
2. Verify the database ID is correct (32 characters, no dashes)
3. Check the workflow logs in GitHub Actions

### Wrong dates
The script adjusts for timezone differences (Clockify stores dates in UTC). If dates are still off, check your Clockify workspace timezone settings.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see [LICENSE](LICENSE) file for details.
