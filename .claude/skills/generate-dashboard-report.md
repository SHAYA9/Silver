# Generate Dashboard Report Skill

Generate a comprehensive dashboard report summarizing vault activity, pending items, and system status.

## Description
This skill reads the current state of the vault and generates an updated Dashboard.md with real-time statistics, recent activity, pending actions, and system health status.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `include_stats` (boolean, optional): Include detailed statistics. Defaults to true.
- `include_logs` (boolean, optional): Include recent log entries. Defaults to true.

## Output
Returns updated dashboard content including:
- System status (Operational/Warning/Error)
- Active watchers count
- Pending actions count
- Recent activity log
- Quick stats (tasks processed, messages handled, actions taken)
- Current alerts

## Usage Example
```
Update the dashboard with current vault statistics and recent activity summary.
```

## Implementation Notes
- Reads from all vault folders
- Counts items in /Needs_Action, /Plans, /Done, /Pending_Approval
- Aggregates recent activity from logs
- Updates /Dashboard.md with timestamp
- Maintains activity history
