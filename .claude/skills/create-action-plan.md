# Create Action Plan Skill

Analyze pending items and create detailed action plans with steps and success criteria.

## Description
This skill reads items from /Needs_Action, analyzes them according to Company_Handbook rules, and creates structured plan files in /Plans folder with clear objectives, steps, and success criteria.

## Input Parameters
- `vault_path` (string, optional): Path to the Obsidian vault. Defaults to current directory.
- `item_type` (string, optional): Type of item to plan - "email", "file", "approval", "all". Defaults to "all".
- `priority_filter` (string, optional): Filter by priority - "high", "medium", "low", "all". Defaults to "all".

## Output
Returns plan creation summary including:
- Number of plans created
- Plan file paths
- Items analyzed
- Priority distribution

## Usage Example
```
Create action plans for all high-priority emails in the Needs_Action folder.
```

## Implementation Notes
- Reads from /Needs_Action folder
- Applies Company_Handbook rules for priority and handling
- Creates plan files with checkboxes for tracking
- Includes resource requirements and success criteria
- Timestamps all created plans
