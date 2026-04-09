"""
Health Check - Monitor system health and restart failed processes
"""
import os
import subprocess
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('HealthCheck')

class HealthCheck:
    def __init__(self, vault_path: str = None):
        self.vault_path = Path(vault_path or './AI_Employee_Vault')
        self.logs_dir = self.vault_path / 'Logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def check_processes(self) -> dict:
        """Check if critical processes are running"""
        processes = {
            'orchestrator': 'orchestrator.py',
            'gmail_watcher': 'gmail_watcher.py',
            'whatsapp_watcher': 'whatsapp_watcher.py',
        }

        status = {}
        for name, process in processes.items():
            try:
                result = subprocess.run(
                    f'pgrep -f "{process}"',
                    shell=True,
                    capture_output=True,
                    text=True
                )
                status[name] = result.returncode == 0
            except Exception as e:
                logger.error(f'Error checking {name}: {e}')
                status[name] = False

        return status

    def check_vault_integrity(self) -> bool:
        """Check if vault structure is intact"""
        required_dirs = [
            'Needs_Action', 'Plans', 'Done', 'Pending_Approval',
            'Approved', 'Rejected', 'Logs', 'Accounting', 'Briefings'
        ]

        for dir_name in required_dirs:
            dir_path = self.vault_path / dir_name
            if not dir_path.exists():
                logger.warning(f'Missing directory: {dir_name}')
                return False

        return True

    def generate_health_report(self) -> dict:
        """Generate comprehensive health report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'vault_path': str(self.vault_path),
            'processes': self.check_processes(),
            'vault_integrity': self.check_vault_integrity(),
            'status': 'healthy'
        }

        # Determine overall status
        if not all(report['processes'].values()):
            report['status'] = 'warning'
        if not report['vault_integrity']:
            report['status'] = 'error'

        return report

    def log_health_report(self, report: dict):
        """Log health report"""
        import json
        log_file = self.logs_dir / 'health_check.json'

        try:
            with open(log_file, 'a') as f:
                f.write(json.dumps(report) + '\n')
        except Exception as e:
            logger.error(f'Failed to log health report: {e}')

if __name__ == '__main__':
    checker = HealthCheck()
    report = checker.generate_health_report()
    checker.log_health_report(report)
    print(f'Health Status: {report["status"]}')
