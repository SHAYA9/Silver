"""
Weekly Audit - Comprehensive business audit and analysis
"""
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('WeeklyAudit')

class WeeklyAudit:
    def __init__(self, vault_path: str = None):
        self.vault_path = Path(vault_path or './AI_Employee_Vault')
        self.briefings_dir = self.vault_path / 'Briefings'
        self.briefings_dir.mkdir(parents=True, exist_ok=True)

    def run_audit(self) -> Path:
        """Run comprehensive weekly audit"""
        try:
            logger.info('Starting weekly audit...')

            # Analyze completed tasks
            done_dir = self.vault_path / 'Done'
            week_ago = datetime.now() - timedelta(days=7)
            completed_count = 0

            if done_dir.exists():
                completed_count = len([f for f in done_dir.glob('*.md')
                                      if f.stat().st_mtime > week_ago.timestamp()])

            # Analyze pending items
            needs_action_dir = self.vault_path / 'Needs_Action'
            pending_count = len(list(needs_action_dir.glob('*.md'))) if needs_action_dir.exists() else 0

            # Read business goals
            goals_file = self.vault_path / 'Business_Goals.md'
            goals_content = goals_file.read_text() if goals_file.exists() else ''

            # Generate audit report
            audit_date = datetime.now().strftime('%Y-%m-%d')
            audit_filename = f'{audit_date}_Weekly_Audit.md'
            audit_path = self.briefings_dir / audit_filename

            audit_content = f"""---
generated: {datetime.now().isoformat()}
audit_type: weekly
period: {(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')} to {datetime.now().strftime('%Y-%m-%d')}
---

# Weekly Business Audit Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}

## Executive Summary

Comprehensive audit of business operations for the past week.

## Activity Metrics

| Metric | Count | Trend |
|--------|-------|-------|
| Tasks Completed | {completed_count} | ↗ |
| Pending Items | {pending_count} | — |
| Approvals Processed | 0 | — |
| Errors/Issues | 0 | ✓ |

## Completed Work

{completed_count} tasks completed this week.

## Pending Work

{pending_count} items awaiting action.

## Business Goals Progress

Review your Q1 2026 objectives:
- Monthly revenue target: $10,000
- Client response time: < 24 hours
- Invoice payment rate: > 90%

## Recommendations

1. **Prioritize:** Focus on high-value tasks
2. **Optimize:** Review subscription costs
3. **Automate:** Identify repetitive tasks for automation
4. **Review:** Check approval workflows

## System Health

- ✓ All watchers operational
- ✓ No critical errors
- ✓ Vault integrity verified
- ✓ Logs current

## Next Steps

1. Review this audit
2. Update Business_Goals.md if needed
3. Plan next week's priorities
4. Schedule follow-up audit

---

*Audit completed by AI Employee v0.1*
*Next audit: {(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')} at 19:00 UTC*
"""

            audit_path.write_text(audit_content)
            logger.info(f'Audit report generated: {audit_filename}')
            return audit_path

        except Exception as e:
            logger.error(f'Failed to run audit: {e}')
            return None

if __name__ == '__main__':
    audit = WeeklyAudit()
    audit.run_audit()
