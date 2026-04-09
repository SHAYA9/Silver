"""
Notification Watcher - Monitors local notification system for important alerts
Safe alternative to Gmail watcher - no email sending capability
"""
import os
import sys
from pathlib import Path
from datetime import datetime
import json

try:
    from .base_watcher import BaseWatcher
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent))
    from base_watcher import BaseWatcher

class NotificationWatcher(BaseWatcher):
    """Monitor local notification files for important alerts"""

    def __init__(self, vault_path: str, notification_path: str = None):
        super().__init__(vault_path, check_interval=60)
        self.notification_path = Path(notification_path or os.getenv('NOTIFICATION_PATH', './notifications'))
        self.notification_path.mkdir(parents=True, exist_ok=True)
        self.processed_notifications = set()

    def check_for_updates(self) -> list:
        """Check for new notification files"""
        notifications = []
        try:
            # Look for .notification files
            for notif_file in self.notification_path.glob('*.notification'):
                if notif_file.name not in self.processed_notifications:
                    try:
                        content = notif_file.read_text()
                        data = json.loads(content)
                        notifications.append(data)
                        self.processed_notifications.add(notif_file.name)
                    except Exception as e:
                        self.logger.error(f'Failed to parse notification: {e}')

            if notifications:
                self.logger.info(f'Found {len(notifications)} new notifications')

        except Exception as e:
            self.logger.error(f'Error checking notifications: {e}')

        return notifications

    def create_action_file(self, notification) -> Path:
        """Create action file from notification"""
        try:
            title = notification.get('title', 'Notification')
            message = notification.get('message', '')
            priority = notification.get('priority', 'medium')
            source = notification.get('source', 'unknown')

            # Create safe filename
            safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '_')).rstrip()
            filename = f'NOTIFICATION_{safe_title}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

            content = f'''---
type: notification
source: {source}
title: {title}
priority: {priority}
received: {datetime.now().isoformat()}
status: pending
---

## Notification: {title}

**Source:** {source}
**Priority:** {priority}
**Received:** {datetime.now().isoformat()}

## Message

{message}

## Suggested Actions

- [ ] Review notification
- [ ] Take action if needed
- [ ] Archive after processing

---

*Created by Notification Watcher*
'''

            filepath = self.needs_action / filename
            filepath.write_text(content)

            self.log_action('notification_detected', {
                'title': title,
                'source': source,
                'priority': priority,
                'file': str(filepath)
            })

            self.logger.info(f'Created action file: {filename}')
            return filepath

        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None

if __name__ == '__main__':
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    watcher = NotificationWatcher(vault_path)
    print('Starting Notification Watcher...')
    watcher.run()
