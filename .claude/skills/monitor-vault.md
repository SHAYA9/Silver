# Monitor Vault Skill

Monitor the vault for changes and trigger appropriate actions based on file movements and updates.

## Description
This skill continuously monitors the vault structure for new files, status changes, and folder movements. It detects when items move between folders (Needs_Action → In_Progress → Done) and triggers corresponding actions.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `watch_interval` (number, optional): Check interval in seconds. Defaults to 60.
- `action_type` (string, optional): Type of action to monitor - "all", "emails", "files", "approvals". Defaults to "all".

## Output
Returns monitoring status including:
- Files detected in each folder
- Status transitions
- Pending approvals
- Recent changes

## Usage Example
```
Monitor the vault for new items in Needs_Action and alert when urgent emails arrive.
```

## Implementation Notes
- Watches /Needs_Action, /Plans, /Pending_Approval, /Done folders
- Detects file creation and movement events
- Respects priority levels from Company_Handbook.md
- Logs all monitoring activity to /Logs folder
- Can be scheduled to run periodically
