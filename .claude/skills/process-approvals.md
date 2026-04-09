# Process Approvals Skill

Handle approval workflows by monitoring /Pending_Approval folder and executing approved actions.

## Description
This skill monitors the /Pending_Approval folder for approval requests, checks the /Approved folder for human approvals, and executes the corresponding actions while logging results.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `auto_execute` (boolean, optional): Automatically execute approved items. Defaults to false.
- `log_actions` (boolean, optional): Log all approval actions. Defaults to true.

## Output
Returns approval processing summary including:
- Pending approvals count
- Approved items processed
- Rejected items archived
- Execution results
- Audit log entries

## Usage Example
```
Check for approved actions and execute them, logging all results to the audit trail.
```

## Implementation Notes
- Monitors /Pending_Approval and /Approved folders
- Respects human-in-the-loop requirements
- Logs all approvals to /Logs folder
- Moves processed items to /Done
- Archives rejected items
