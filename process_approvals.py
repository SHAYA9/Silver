"""
Process Approvals - Execute approved items and move to Done
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from email.utils import parseaddr

from mcp_servers.email_mcp import EmailMCPServer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('ProcessApprovals')


class ApprovalProcessor:
    def __init__(self, vault_path: str = './AI_Employee_Vault'):
        self.vault_path = Path(vault_path)
        self.approved_dir = self.vault_path / 'Approved'
        self.needs_action_dir = self.vault_path / 'Needs_Action'
        self.done_dir = self.vault_path / 'Done'
        self.logs_dir = self.vault_path / 'Logs'
        self.done_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.email_server = EmailMCPServer(vault_path=str(self.vault_path))

    def process(self) -> dict:
        approved_items = list(self.approved_dir.rglob('*.md'))
        processed = 0
        skipped = 0
        errors = 0
        replied_message_ids = set()

        # Pass 1: process explicit reply approvals first (preferred workflow).
        for item in approved_items:
            try:
                if not item.exists():
                    continue
                content = item.read_text(encoding='utf-8', errors='ignore')
                item_type = self._extract_field(content, 'type') or 'unknown'
                message_id = self._extract_field(content, 'message_id')
                if item_type != 'email_reply':
                    continue

                ok, reply_message_id = self._process_email_reply_approval(item, content)
                if ok:
                    processed += 1
                    if reply_message_id:
                        replied_message_ids.add(reply_message_id)
                else:
                    errors += 1
            except Exception as e:
                if isinstance(e, FileNotFoundError):
                    continue
                errors += 1
                logger.error(f'Failed processing {item.name}: {e}')

        # Pass 2: process email approvals (fallback path).
        for item in approved_items:
            try:
                if not item.exists():
                    continue
                content = item.read_text(encoding='utf-8', errors='ignore')
                item_type = self._extract_field(content, 'type') or 'unknown'
                message_id = self._extract_field(content, 'message_id')

                if item_type == 'email' and message_id:
                    if message_id in replied_message_ids:
                        # Reply already sent from Email_Replies file; archive this approval only.
                        self._archive_approved_email_only(item, message_id)
                        processed += 1
                        continue
                    ok = self._process_email_approval(item, message_id, content)
                    if ok:
                        processed += 1
                    else:
                        errors += 1
                else:
                    skipped += 1
                    logger.info(f'Skipped unsupported approval file: {item.name}')
            except Exception as e:
                if isinstance(e, FileNotFoundError):
                    continue
                errors += 1
                logger.error(f'Failed processing {item.name}: {e}')

        result = {
            'processed': processed,
            'skipped': skipped,
            'errors': errors,
            'total': len(approved_items),
        }
        logger.info(f'Approval processing result: {result}')
        return result

    def _extract_message_id_from_source(self, source_value: str) -> str | None:
        """Extract message id from source field like EMAIL_<id>.md"""
        if not source_value:
            return None
        src = source_value.strip()
        if src.upper().startswith('EMAIL_') and src.lower().endswith('.md'):
            return src[6:-3]
        return None

    def _archive_approved_email_only(self, approved_file: Path, message_id: str):
        """Archive approved email file when reply already handled via email_reply."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        done_approved_name = f'APPROVED_{timestamp}_{approved_file.name}'
        done_approved_path = self.done_dir / done_approved_name
        approved_file.rename(done_approved_path)
        self._log_action(
            action_type='approval_archived',
            details={
                'type': 'email',
                'message_id': message_id,
                'approved_file': str(done_approved_path),
                'reason': 'reply_already_sent_via_email_reply',
            }
        )

    def _process_email_reply_approval(self, approved_file: Path, approved_content: str) -> tuple[bool, str | None]:
        """Process Claude-style email reply approvals from Approved/Email_Replies."""
        source_value = self._extract_field(approved_content, 'source') or ''
        message_id = self._extract_message_id_from_source(source_value)

        source_path = self.needs_action_dir / source_value if source_value else None
        source_content = ''
        if source_path and source_path.exists():
            source_content = source_path.read_text(encoding='utf-8', errors='ignore')

        from_field = self._extract_field(source_content, 'from') or ''
        to_email = parseaddr(from_field)[1]
        subject = self._extract_field(approved_content, 'subject') or self._extract_field(source_content, 'subject') or 'No Subject'

        # Extract markdown reply body section first; fallback to frontmatter key.
        reply_body = ''
        if '## Reply Content' in approved_content:
            reply_body = approved_content.split('## Reply Content', 1)[1].split('---', 1)[0].strip()
        if not reply_body:
            reply_body = self._extract_field(approved_content, 'reply_body') or ''
        if not reply_body:
            reply_body = 'Thanks for your email. I received your message and will follow up shortly.'

        if not to_email:
            self._log_action(
                action_type='approval_execution_failed',
                details={
                    'type': 'email_reply',
                    'message_id': message_id,
                    'reason': 'recipient_email_not_found',
                    'source': source_value,
                }
            )
            logger.error(f'Cannot send reply for {approved_file.name}: recipient email not found')
            return False, message_id

        send_result = self.email_server.send_email(
            to=to_email,
            subject=subject,
            body=reply_body
        )
        if not send_result.get('success'):
            self._log_action(
                action_type='approval_execution_failed',
                details={
                    'type': 'email_reply',
                    'message_id': message_id,
                    'reason': 'send_failed',
                    'error': send_result.get('error')
                }
            )
            logger.error(f'Email reply send failed for {approved_file.name}: {send_result.get("error")}')
            return False, message_id

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        done_reply_name = f'APPROVED_REPLY_{timestamp}_{approved_file.name}'
        done_reply_path = self.done_dir / done_reply_name
        approved_file.rename(done_reply_path)

        moved_source = False
        if source_path and source_path.exists():
            done_source_name = f'PROCESSED_{timestamp}_{source_path.name}'
            done_source_path = self.done_dir / done_source_name
            source_path.rename(done_source_path)
            moved_source = True

        self._log_action(
            action_type='approval_executed',
            details={
                'type': 'email_reply',
                'message_id': message_id,
                'source': source_value,
                'sent_to': to_email,
                'reply_subject': subject,
                'gmail_message_id': send_result.get('message_id'),
                'approved_file': str(done_reply_path),
                'source_moved': moved_source,
                'execution': 'sent_and_archived_to_done',
            }
        )
        logger.info(f'Executed approved email reply workflow for message_id={message_id}')
        return True, message_id

    def _process_email_approval(self, approved_file: Path, message_id: str, approved_content: str) -> bool:
        source_name = f'EMAIL_{message_id}.md'
        source_path = self.needs_action_dir / source_name
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        source_content = ''
        if source_path.exists():
            source_content = source_path.read_text(encoding='utf-8', errors='ignore')

        from_field = self._extract_field(approved_content, 'from') or self._extract_field(source_content, 'from') or ''
        subject = self._extract_field(approved_content, 'subject') or self._extract_field(source_content, 'subject') or 'No Subject'
        to_email = parseaddr(from_field)[1]

        if not to_email:
            self._log_action(
                action_type='approval_execution_failed',
                details={
                    'type': 'email',
                    'message_id': message_id,
                    'reason': 'recipient_email_not_found',
                    'from_field': from_field
                }
            )
            logger.error(f'Cannot send reply for {approved_file.name}: recipient email not found')
            return False

        reply_subject = subject if subject.lower().startswith('re:') else f'Re: {subject}'
        reply_body = self._extract_field(approved_content, 'reply_body') or (
            'Thanks for your email. I received your message and will follow up shortly.'
        )

        send_result = self.email_server.send_email(
            to=to_email,
            subject=reply_subject,
            body=reply_body
        )

        if not send_result.get('success'):
            self._log_action(
                action_type='approval_execution_failed',
                details={
                    'type': 'email',
                    'message_id': message_id,
                    'reason': 'send_failed',
                    'error': send_result.get('error')
                }
            )
            logger.error(f'Email send failed for {approved_file.name}: {send_result.get("error")}')
            return False

        done_approved_name = f'APPROVED_{timestamp}_{approved_file.name}'
        done_approved_path = self.done_dir / done_approved_name
        approved_file.rename(done_approved_path)

        moved_source = False
        if source_path.exists():
            done_source_name = f'PROCESSED_{timestamp}_{source_path.name}'
            done_source_path = self.done_dir / done_source_name
            source_path.rename(done_source_path)
            moved_source = True

        self._log_action(
            action_type='approval_executed',
            details={
                'type': 'email',
                'message_id': message_id,
                'sent_to': to_email,
                'reply_subject': reply_subject,
                'gmail_message_id': send_result.get('message_id'),
                'approved_file': str(done_approved_path),
                'source_moved': moved_source,
                'execution': 'sent_and_archived_to_done',
            }
        )
        logger.info(f'Executed approved email workflow for message_id={message_id}')
        return True

    def _extract_field(self, content: str, key: str) -> str | None:
        token = f'{key}:'
        for line in content.splitlines():
            if line.strip().startswith(token):
                return line.split(token, 1)[1].strip()
        return None

    def _log_action(self, action_type: str, details: dict):
        log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'details': details
        }
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')


if __name__ == '__main__':
    processor = ApprovalProcessor()
    result = processor.process()
    print(f'Result: {result}')
