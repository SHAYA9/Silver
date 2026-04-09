# Process Inbox Skill

Process emails and files from the Needs_Action folder, create plans, and update the dashboard.

## Description
This skill reads pending actions from the vault, analyzes them according to the Company Handbook rules, creates execution plans, and updates the dashboard with activity.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `max_items` (number, optional): Maximum number of items to process. Defaults to 10.

## Output
Returns a summary of processed items including:
- Number of items processed
- Priority breakdown (high/medium/low)
- Plans created
- Dashboard updates

## Usage Example
```
Process all pending emails in the vault, prioritize urgent ones, and create action plans for each.
```

## Implementation Notes
- Reads from /Needs_Action folder
- Respects priority rules from Company_Handbook.md
- Creates plan files in /Plans folder
- Updates Dashboard.md with recent activity
- Moves processed items to /Done when complete
