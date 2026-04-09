"""
Gmail Watcher - Monitors Gmail for unread important emails
Requires: Google service account credentials file
"""
import os
import sys
from pathlib import Path
from datetime import datetime

# Handle both direct execution and module import
try:
    from .base_watcher import BaseWatcher
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent))
    from base_watcher import BaseWatcher

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

try:
    from google.oauth2 import service_account
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:
    print("Install required packages: pip install google-auth google-api-python-client google-auth-oauthlib")
    exit(1)

class GmailWatcher(BaseWatcher):
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def __init__(self, vault_path: str, credentials_path: str = None):
        super().__init__(vault_path, check_interval=120)
        # Use absolute path to service account
        if credentials_path:
            self.credentials_path = credentials_path
        else:
            # Try multiple locations
            paths_to_try = [
                Path('./service_account.json'),
                Path(__file__).parent.parent / 'service_account.json',
                Path(os.getenv('GMAIL_CREDENTIALS_PATH', './service_account.json'))
            ]
            self.credentials_path = None
            for p in paths_to_try:
                if p.exists():
                    self.credentials_path = str(p.absolute())
                    break
            if not self.credentials_path:
                self.credentials_path = str(paths_to_try[0].absolute())

        self.processed_ids = set()
        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth or service account"""
        try:
            # Try OAuth first (authorized_user.json)
            auth_file = Path('authorized_user.json')
            if auth_file.exists():
                try:
                    creds = Credentials.from_authorized_user_file(auth_file, self.SCOPES)
                    self.service = build('gmail', 'v1', credentials=creds)
                    self.logger.info('Gmail authentication successful (OAuth)')
                    return
                except Exception as e:
                    self.logger.debug(f'OAuth failed: {e}')

            # Try service account as fallback
            creds_file = Path(self.credentials_path)
            if creds_file.exists():
                try:
                    credentials = service_account.Credentials.from_service_account_file(
                        str(creds_file),
                        scopes=self.SCOPES
                    )
                    self.service = build('gmail', 'v1', credentials=credentials)
                    self.logger.info('Gmail authentication successful (service account)')
                    return
                except Exception as e:
                    self.logger.debug(f'Service account failed: {e}')

            # If both fail, guide user
            self.logger.error('Gmail authentication failed')
            self.logger.info('Option 1: Run: python setup_gmail_auth.py (OAuth)')
            self.logger.info('Option 2: Use service account with domain-wide delegation')

        except Exception as e:
            self.logger.error(f'Gmail authentication error: {e}')

    def check_for_updates(self) -> list:
        """Check for unread important emails"""
        if not self.service:
            return []

        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            new_messages = [m for m in messages if m['id'] not in self.processed_ids]

            if new_messages:
                self.logger.info(f'Found {len(new_messages)} new important emails')

            return new_messages
        except Exception as e:
            self.logger.error(f'Failed to check Gmail: {e}')
            return []

    def create_action_file(self, message) -> Path:
        """Create action file for email"""
        try:
            msg = self.service.users().messages().get(
                userId='me',
                id=message['id'],
                format='full'
            ).execute()

            headers = {h['name']: h['value'] for h in msg['payload'].get('headers', [])}

            # Extract body
            body = ''
            if 'parts' in msg['payload']:
                for part in msg['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data', '')
                        if data:
                            import base64
                            body = base64.urlsafe_b64decode(data).decode('utf-8')
                            break
            else:
                data = msg['payload']['body'].get('data', '')
                if data:
                    import base64
                    body = base64.urlsafe_b64decode(data).decode('utf-8')

            content = f'''---
type: email
from: {headers.get('From', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {datetime.now().isoformat()}
priority: high
status: pending
message_id: {message['id']}
---

## Email from {headers.get('From', 'Unknown')}

**Subject:** {headers.get('Subject', 'No Subject')}

**Received:** {headers.get('Date', 'Unknown')}

## Content

{body[:500]}...

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---

*Created by Gmail Watcher*
'''

            filepath = self.needs_action / f'EMAIL_{message["id"]}.md'
            filepath.write_text(content)
            self.processed_ids.add(message['id'])

            self.log_action('email_detected', {
                'from': headers.get('From', 'Unknown'),
                'subject': headers.get('Subject', 'No Subject'),
                'file': str(filepath)
            })

            self.logger.info(f'Created action file: {filepath.name}')
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None

if __name__ == '__main__':
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    watcher = GmailWatcher(vault_path)
    watcher.run()
