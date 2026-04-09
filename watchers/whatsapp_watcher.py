"""
WhatsApp Watcher - Monitors WhatsApp Web for urgent messages
Uses Playwright for browser automation
Requires: playwright, python-dotenv
"""
import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Handle both direct execution and module import
try:
    from .base_watcher import BaseWatcher
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent))
    from base_watcher import BaseWatcher

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Install required packages: pip install playwright")
    print("Then run: playwright install")
    exit(1)

class WhatsAppWatcher(BaseWatcher):
    def __init__(self, vault_path: str, session_path: str = None, headless: bool = True):
        super().__init__(vault_path, check_interval=30)
        self.session_path = Path(session_path or os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session'))
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.headless = headless
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'emergency', 'critical']
        self.recent_hits = {}
        self.dedupe_window_seconds = 300
        self.seen_store = self.vault_path / 'Logs' / 'whatsapp_seen.json'
        self.seen_events = self._load_seen_events()
        self.playwright = None
        self.browser = None
        self.page = None
        self.ready_selectors = [
            '[data-testid="chat-list"]',
            '#side',
            '#pane-side',
            '[data-testid="chatlist-search"]',
            '[data-testid="chat-list-search"]',
            'div[aria-label="Chat list"]'
        ]

    def _wait_until_ready(self, timeout_ms: int = 30000) -> bool:
        """Return True when WhatsApp main UI is visible."""
        try:
            self.page.wait_for_load_state('domcontentloaded', timeout=timeout_ms)
        except Exception:
            pass

        for selector in self.ready_selectors:
            try:
                self.page.wait_for_selector(selector, timeout=5000)
                return True
            except Exception:
                continue

        # Detect explicit QR/login screen to avoid misleading warning.
        try:
            if self.page.query_selector('canvas[aria-label="Scan me!"]') or self.page.query_selector('[data-testid="qrcode"]'):
                self.logger.warning('WhatsApp Web requires QR scan/login')
                return False
        except Exception:
            pass

        # One final short retry window after initial render.
        try:
            self.page.wait_for_timeout(min(timeout_ms, 3000))
        except Exception:
            pass
        for selector in self.ready_selectors:
            try:
                if self.page.query_selector(selector):
                    return True
            except Exception:
                continue
        try:
            self.logger.warning(
                f'UI readiness failed. url={self.page.url} title={self.page.title()}'
            )
        except Exception:
            pass
        return False

    def _cleanup_recent_hits(self):
        """Drop dedupe entries older than the configured window."""
        now_ts = datetime.now().timestamp()
        stale_keys = [k for k, ts in self.recent_hits.items() if (now_ts - ts) > self.dedupe_window_seconds]
        for key in stale_keys:
            del self.recent_hits[key]

        stale_seen = [k for k, ts in self.seen_events.items() if (now_ts - ts) > self.dedupe_window_seconds]
        for key in stale_seen:
            del self.seen_events[key]
        if stale_seen:
            self._save_seen_events()

    def _load_seen_events(self) -> dict:
        """Load persistent seen events to avoid duplicates across restarts."""
        try:
            if self.seen_store.exists():
                data = json.loads(self.seen_store.read_text(encoding='utf-8'))
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
        return {}

    def _save_seen_events(self):
        """Persist seen events cache."""
        try:
            self.seen_store.parent.mkdir(parents=True, exist_ok=True)
            self.seen_store.write_text(json.dumps(self.seen_events), encoding='utf-8')
        except Exception:
            pass

    def _build_event_key(self, chat_name: str, preview: str) -> str:
        return f'{chat_name.strip().lower()}|{preview.strip().lower()[:120]}'

    def _is_duplicate_hit(self, chat_name: str, preview: str) -> bool:
        """Return True if same chat/preview was recently captured."""
        self._cleanup_recent_hits()
        key = self._build_event_key(chat_name, preview)
        now_ts = datetime.now().timestamp()
        last_ts = self.recent_hits.get(key)
        if last_ts and (now_ts - last_ts) <= self.dedupe_window_seconds:
            return True
        seen_ts = self.seen_events.get(key)
        if seen_ts and (now_ts - float(seen_ts)) <= self.dedupe_window_seconds:
            return True
        self.recent_hits[key] = now_ts
        self.seen_events[key] = now_ts
        self._save_seen_events()
        return False

    def _row_is_unread(self, row) -> bool:
        """Best-effort unread detection on a visible chat row."""
        unread_markers = [
            '[data-testid="icon-unread-count"]',
            'span[aria-label*="unread"]',
            '[aria-label*=" unread"]'
        ]
        for marker in unread_markers:
            try:
                if row.query_selector(marker):
                    return True
            except Exception:
                continue
        return False

    def _ensure_browser(self):
        """Start Playwright session once and reuse it across checks."""
        if self.browser and self.page:
            return True

        try:
            if not self.playwright:
                self.playwright = sync_playwright().start()

            self.browser = self.playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=self.headless,
                viewport={'width': 1280, 'height': 720}
            )
            self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
            return True
        except Exception as e:
            self.logger.error(f'Failed to initialize browser session: {e}')
            self._reset_browser()
            return False

    def _reset_browser(self):
        """Close and reset browser state after failures."""
        try:
            if self.browser:
                self.browser.close()
        except Exception:
            pass
        try:
            if self.playwright:
                self.playwright.stop()
        except Exception:
            pass
        self.browser = None
        self.page = None
        self.playwright = None

    def check_for_updates(self) -> list:
        """Check for unread messages with keywords"""
        messages = []
        try:
            if not self._ensure_browser():
                return []

            if 'web.whatsapp.com' not in (self.page.url or ''):
                self.page.goto('https://web.whatsapp.com', wait_until='networkidle')

            if not self._wait_until_ready(timeout_ms=30000):
                self.logger.warning('WhatsApp UI not ready (selector mismatch or login required)')
                return []

            # Find unread chats
            try:
                row_selectors = [
                    '#pane-side [role="listitem"]',
                    '#pane-side div[data-testid*="cell-frame"]',
                    '#pane-side div[tabindex=\"-1\"]'
                ]
                rows = []
                for row_selector in row_selectors:
                    rows.extend(self.page.query_selector_all(row_selector))

                seen_in_cycle = set()
                for row in rows:
                    try:
                        if not self._row_is_unread(row):
                            continue

                        row_text = row.inner_text().lower()
                        if not any(kw in row_text for kw in self.keywords):
                            continue

                        chat_name_elem = row.query_selector('[title]')
                        chat_name = chat_name_elem.get_attribute('title') if chat_name_elem else 'Unknown'
                        preview = row_text[:100]

                        if chat_name == 'Unknown':
                            continue
                        event_key = self._build_event_key(chat_name, preview)
                        if event_key in seen_in_cycle:
                            continue
                        seen_in_cycle.add(event_key)

                        if self._is_duplicate_hit(chat_name, preview):
                            continue

                        messages.append({
                            'chat_name': chat_name,
                            'preview': preview,
                            'timestamp': datetime.now().isoformat()
                        })
                        self.logger.info(f'Found keyword match from visible chat: {chat_name}')
                    except Exception:
                        continue

            except Exception as e:
                self.logger.error(f'Error querying chats: {e}')

        except Exception as e:
            self.logger.error(f'WhatsApp check failed: {e}')
            self._reset_browser()

        return messages

    def create_action_file(self, message) -> Path:
        """Create action file for WhatsApp message"""
        try:
            chat_name = message.get('chat_name', 'Unknown')
            preview = message.get('preview', '')
            timestamp = message.get('timestamp', datetime.now().isoformat())

            if chat_name == 'Unknown':
                self.logger.info('Skipping action file for unknown chat match')
                return None

            # Create safe filename
            safe_name = ''.join(c for c in chat_name if c.isalnum() or c in (' ', '_')).rstrip()
            filename = f'WHATSAPP_{safe_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

            content = f'''---
type: whatsapp
from: {chat_name}
received: {timestamp}
priority: high
status: pending
---

## WhatsApp Message from {chat_name}

**Received:** {timestamp}

## Message Preview

{preview}

## Suggested Actions

- [ ] Read full message on WhatsApp
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---

*Created by WhatsApp Watcher*
'''

            filepath = self.needs_action / filename
            filepath.write_text(content)

            self.log_action('whatsapp_detected', {
                'from': chat_name,
                'preview': preview[:100],
                'file': str(filepath)
            })

            self.logger.info(f'Created action file: {filename}')
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None

if __name__ == '__main__':
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    watcher = WhatsAppWatcher(vault_path, headless=False)
    print('Starting WhatsApp Watcher...')
    print('Note: You may need to scan QR code on first run')
    watcher.run()
