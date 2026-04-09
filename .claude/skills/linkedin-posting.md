# LinkedIn Posting Skill

Automatically post business updates to LinkedIn with human-in-the-loop approval.

## Description

This skill reads business content from /Plans or /Done folders, generates LinkedIn posts, and publishes them after human approval. It tracks all posts and generates engagement summaries.

## Input Parameters

- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `auto_draft` (boolean, optional): Automatically create drafts from completed tasks. Defaults to true.
- `require_approval` (boolean, optional): Require human approval before posting. Defaults to true.

## Output

Returns posting summary including:
- Posts drafted
- Posts approved and published
- LinkedIn URLs
- Engagement metrics (if available)
- Audit log entries

## Usage Example

```
Generate LinkedIn posts from this week's completed projects and post them after approval.
```

## Implementation Notes

- Reads from /Plans and /Done folders
- Creates draft posts in /Pending_Approval/LinkedIn/
- Uses Playwright for browser automation
- Requires LinkedIn credentials (stored securely)
- Logs all posts to /Logs
- Tracks engagement metrics
- Implements rate limiting (max 3 posts per day)

## LinkedIn Post Template

```
🚀 [Project/Achievement Title]

[Brief description of what was accomplished]

Key highlights:
• [Achievement 1]
• [Achievement 2]
• [Achievement 3]

[Call to action or reflection]

#business #automation #entrepreneurship
```

## Security Notes

- LinkedIn credentials stored in environment variables
- Never auto-post without approval
- All posts logged with timestamp and content
- Rate limiting prevents spam
- Audit trail maintained for compliance
