"""
Scheduler - Sets up automated tasks for the AI Employee
Supports both Windows Task Scheduler and cron (Linux/Mac)
"""
import os
import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('Scheduler')

class AIEmployeeScheduler:
    def __init__(self, vault_path: str = None):
        self.vault_path = Path(vault_path or os.getenv('VAULT_PATH', './AI_Employee_Vault'))
        self.project_root = Path(__file__).parent.absolute()
        self.platform = sys.platform

    def create_windows_tasks(self):
        """Create Windows Task Scheduler tasks"""
        if self.platform != 'win32':
            logger.warning('Not on Windows, skipping Task Scheduler setup')
            return

        # Get absolute path
        project_root = str(self.project_root)

        tasks = [
            {
                'name': 'AI_Employee_Morning_Briefing',
                'schedule': 'DAILY',
                'time': '08:00',
                'script': 'claude_briefing.py',
                'description': 'Generate morning CEO briefing'
            },
            {
                'name': 'AI_Employee_Weekly_Audit',
                'schedule': 'WEEKLY',
                'day': 'SUN',
                'time': '19:00',
                'script': 'weekly_audit.py',
                'description': 'Run weekly business audit'
            },
            {
                'name': 'AI_Employee_Process_Inbox',
                'schedule': 'HOURLY',
                'script': 'process_inbox.py',
                'description': 'Process pending items every hour'
            },
            {
                'name': 'AI_Employee_Health_Check',
                'schedule': 'HOURLY',
                'script': 'health_check.py',
                'description': 'Check system health every hour'
            }
        ]

        for task in tasks:
            self._create_windows_task(task, project_root)

    def _create_windows_task(self, task: dict, project_root: str):
        """Create a single Windows Task Scheduler task"""
        try:
            name = task['name']
            schedule = task['schedule']
            script = task['script']

            # Build full path to script
            script_path = os.path.join(project_root, script)

            # Build schtasks command
            cmd = f'schtasks /create /tn "AI_Employee\\{name}" /tr "python {script_path}" /sc {schedule.lower()} /f'

            if schedule == 'DAILY':
                cmd += f' /st {task.get("time", "08:00")}'
            elif schedule == 'WEEKLY':
                cmd += f' /d {task.get("day", "SUN")} /st {task.get("time", "19:00")}'

            logger.info(f'Creating task: {name}')
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f'OK: Task created: {name}')
            else:
                logger.error(f'FAIL: {result.stderr}')

        except Exception as e:
            logger.error(f'Error creating task: {e}')

    def create_cron_jobs(self):
        """Create cron jobs for Linux/Mac"""
        if self.platform == 'win32':
            logger.warning('Not on Linux/Mac, skipping cron setup')
            return

        cron_jobs = [
            ('0 8 * * *', f'python {self.project_root}/claude_briefing.py', 'Morning briefing'),
            ('0 19 * * 0', f'python {self.project_root}/weekly_audit.py', 'Weekly audit'),
            ('0 * * * *', f'python {self.project_root}/process_inbox.py', 'Process inbox'),
            ('0 * * * *', f'python {self.project_root}/health_check.py', 'Health check'),
        ]

        crontab_content = '# AI Employee Automation Tasks\n'
        for schedule, command, description in cron_jobs:
            crontab_content += f'{schedule} {command} # {description}\n'

        try:
            # Write to temporary file
            temp_cron = Path('/tmp/ai_employee_cron.txt')
            temp_cron.write_text(crontab_content)

            # Install crontab
            result = subprocess.run(f'crontab {temp_cron}', shell=True, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info('OK: Cron jobs installed')
                temp_cron.unlink()
            else:
                logger.error(f'FAIL: {result.stderr}')

        except Exception as e:
            logger.error(f'Error setting up cron: {e}')

    def setup_all(self):
        """Set up all scheduled tasks"""
        logger.info('Setting up AI Employee scheduling...')

        if self.platform == 'win32':
            self.create_windows_tasks()
        else:
            self.create_cron_jobs()

        logger.info('Scheduling setup complete')

if __name__ == '__main__':
    scheduler = AIEmployeeScheduler()
    scheduler.setup_all()
