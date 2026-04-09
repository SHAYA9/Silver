# Archive Completed Items Skill

Move completed items from active folders to /Done and maintain audit trail.

## Description
This skill identifies completed tasks and items, moves them to the /Done folder, and maintains an audit log of all archived items with timestamps and completion status.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `source_folders` (array, optional): Folders to archive from. Defaults to ["/Plans", "/Needs_Action"].
- `archive_logs` (boolean, optional): Create archive log entries. Defaults to true.

## Output
Returns archival summary including:
- Items archived
- Source folders processed
- Archive log created
- Completion timestamps

## Usage Example
```
Archive all completed plans and processed emails to the Done folder.
```

## Implementation Notes
- Reads completion status from file metadata
- Moves items to /Done with timestamp
- Creates archive log entries
- Maintains file history
- Updates Dashboard.md statistics
