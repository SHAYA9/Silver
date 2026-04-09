"""
LinkedIn Posting Automation - Posts business updates to LinkedIn
Uses Playwright for browser automation
"""
import os
import json
from pathlib import Path
from datetime import datetime
import logging

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Install: pip install playwright")
    exit(1)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('LinkedInPoster')

class LinkedInPoster:
    def __init__(self, vault_path: str = None, session_path: str = None):
        self.vault_path = Path(vault_path or os.getenv('VAULT_PATH', './AI_Employee_Vault'))
        self.session_path = Path(session_path or os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session'))
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.posts_today = 0
        self.max_posts_per_day = 3
        self.browser_channels = ['msedge', 'chrome', None]

    def _launch_context(self, playwright):
        """Launch persistent browser context with channel fallback."""
        last_error = None
        for channel in self.browser_channels:
            try:
                kwargs = {
                    'user_data_dir': str(self.session_path),
                    'headless': False,
                    'viewport': {'width': 1280, 'height': 720}
                }
                if channel:
                    kwargs['channel'] = channel
                return playwright.chromium.launch_persistent_context(**kwargs)
            except Exception as e:
                last_error = e
                continue
        raise last_error

    def _click_first(self, page, selectors, timeout=2500):
        """Click first available selector and return True if clicked."""
        for selector in selectors:
            try:
                page.wait_for_selector(selector, timeout=timeout)
                page.click(selector)
                return True
            except Exception:
                continue
        return False

    def _handle_optional_steps(self, page):
        """Handle optional UI prompts that may appear before final Post."""
        optional_selectors = [
            'button:has-text("Next")',
            'button:has-text("Done")',
            'button:has-text("Save")',
            'button:has-text("Got it")',
            'button:has-text("Continue")',
            'button:has-text("Not now")',
            'button:has-text("Anyone")',
            'button:has-text("Connections only")'
        ]
        # Run a few passes because LinkedIn can show sequential prompts.
        for _ in range(3):
            clicked = self._click_first(page, optional_selectors, timeout=1500)
            if not clicked:
                break
            page.wait_for_timeout(800)

    def _handle_audience_dialog(self, page):
        """Handle LinkedIn audience/visibility modal that can block posting."""
        audience_selectors = [
            'button:has-text("Anyone")',
            'label:has-text("Anyone")',
            'button:has-text("Connections only")',
            'label:has-text("Connections only")',
        ]
        self._click_first(page, audience_selectors, timeout=1200)

        confirm_selectors = [
            'button:has-text("Done")',
            'button:has-text("Save")',
            'button:has-text("Apply")',
        ]
        self._click_first(page, confirm_selectors, timeout=1500)

    def generate_post_from_plan(self, plan_file: Path) -> str:
        """Generate LinkedIn post from plan file"""
        try:
            content = plan_file.read_text()

            # Extract key information
            lines = content.split('\n')
            title = ''
            achievements = []
            objective = ''

            for line in lines:
                if line.startswith('# '):
                    title = line.replace('# ', '').strip()
                elif line.startswith('- '):
                    achievements.append(line.replace('- ', '').strip())
                elif line.lower().startswith('process ') and not objective:
                    objective = line.strip()

            if not title:
                title = plan_file.stem.replace('_', ' ')

            top_points = [a for a in achievements if a and len(a) > 3][:3]
            if not top_points:
                top_points = [
                    'Reviewed current workflow and identified bottlenecks',
                    'Implemented automation steps to reduce manual effort',
                    'Added approval checkpoints for safer execution'
                ]

            # Create post with a strong hook + value + CTA
            post = f"""Small systems improvements create big business momentum.

Today we made progress on: {title}
"""
            if objective:
                post += f"\nGoal: {objective}\n"

            post += "\nWhat moved forward:\n"
            for point in top_points:
                post += f"• {point}\n"

            post += """
Next focus: execution speed + quality at scale.

If you're building similar workflows, I'd love to compare notes.

Note: This post was drafted and published by my AI employee system.

#business #automation #entrepreneurship #innovation"""

            return post
        except Exception as e:
            logger.error(f'Failed to generate post: {e}')
            return None

    def create_approval_request(self, post_content: str, source_file: str) -> Path:
        """Create approval request for LinkedIn post"""
        try:
            approval_dir = self.vault_path / 'Pending_Approval' / 'LinkedIn'
            approval_dir.mkdir(parents=True, exist_ok=True)

            source_stem = Path(source_file).stem
            safe_source = ''.join(c for c in source_stem if c.isalnum() or c in ('_', '-'))[:40]
            filename = f'LINKEDIN_POST_{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}_{safe_source}.md'
            filepath = approval_dir / filename

            content = f"""---
type: linkedin_post
source: {source_file}
created: {datetime.now().isoformat()}
status: pending_approval
---

## LinkedIn Post for Approval

**Created:** {datetime.now().isoformat()}

## Post Content

{post_content}

## Actions

- [ ] Approve and post
- [ ] Edit and resubmit
- [ ] Reject

To approve: Move this file to /Approved/LinkedIn/

---

*Created by LinkedIn Posting Automation*
"""

            filepath.write_text(content, encoding='utf-8')
            logger.info(f'Created approval request: {filename}')
            return filepath
        except Exception as e:
            logger.error(f'Failed to create approval request: {e}')
            return None

    def post_to_linkedin(self, post_content: str) -> dict:
        """Post content to LinkedIn using Playwright"""
        if self.posts_today >= self.max_posts_per_day:
            return {'success': False, 'error': 'Daily post limit reached'}

        try:
            with sync_playwright() as p:
                browser = self._launch_context(p)

                if not browser.pages:
                    page = browser.new_page()
                else:
                    page = browser.pages[0]

                # Navigate to LinkedIn
                page.goto('https://www.linkedin.com/feed/', wait_until='domcontentloaded')
                page.wait_for_timeout(3000)
                if 'linkedin.com/login' in (page.url or ''):
                    return {'success': False, 'error': 'LinkedIn session not logged in'}

                # Open composer with resilient selectors.
                composer_selectors = [
                    '[aria-label="Start a post"]',
                    'button:has-text("Start a post")',
                    'button:has-text("Create a post")'
                ]
                opened = False
                for selector in composer_selectors:
                    try:
                        page.wait_for_selector(selector, timeout=7000)
                        page.click(selector)
                        opened = True
                        break
                    except Exception:
                        continue
                if not opened:
                    try:
                        # Some LinkedIn layouts render "Start a post" text inside a paragraph
                        # and attach click behavior to an ancestor role=button container.
                        entry_text = page.locator('p:has-text("Start a post")').first
                        if entry_text.count() > 0:
                            entry_button = entry_text.locator('xpath=ancestor::*[@role="button"][1]').first
                            entry_button.click()
                            opened = True
                    except Exception:
                        pass
                if not opened:
                    return {'success': False, 'error': 'Could not open LinkedIn composer'}

                # Prefer post modal/container scope to avoid matching feed editors.
                page.wait_for_timeout(2000)
                dialog = None
                dialog_selectors = [
                    '[role="dialog"]',
                    'div.share-box-feed-entry__closed-share-box',
                    'div.artdeco-modal'
                ]
                for selector in dialog_selectors:
                    try:
                        candidate = page.query_selector(selector)
                        if candidate:
                            dialog = candidate
                            break
                    except Exception:
                        continue

                editor_selectors = [
                    '[role="textbox"][contenteditable="true"]',
                    'div.ql-editor[contenteditable="true"]',
                    '[contenteditable="true"]'
                ]
                text_area = None
                for selector in editor_selectors:
                    try:
                        if dialog:
                            text_area = dialog.query_selector(selector)
                        if not text_area:
                            text_area = page.query_selector(selector)
                        if text_area:
                            break
                    except Exception:
                        continue
                if not text_area:
                    return {'success': False, 'error': 'LinkedIn post editor not found'}

                # Type post
                text_area.click()
                try:
                    text_area.fill(post_content)
                except Exception:
                    page.keyboard.type(post_content, delay=10)

                # Handle optional prompts before final post action.
                self._handle_optional_steps(page)
                self._handle_audience_dialog(page)

                # Click Post button
                post_btn_selectors = [
                    '[role="dialog"] button:has-text("Post")',
                    '[role="dialog"] button[aria-label*="Post"]',
                    'button:has-text("Post")',
                    'button:has-text("Publish")',
                    'div.share-actions__primary-action button',
                    '[data-test-id="share-post-button"]'
                ]
                posted = False
                for selector in post_btn_selectors:
                    try:
                        target = dialog.query_selector(selector) if dialog else None
                        if target:
                            target.click()
                            posted = True
                            break
                        page.wait_for_selector(selector, timeout=7000)
                        page.click(selector)
                        posted = True
                        break
                    except Exception:
                        # Try clearing audience dialog and retry.
                        self._handle_audience_dialog(page)
                        continue
                if not posted:
                    # Final fallback for composer submission on some layouts.
                    page.keyboard.press('Control+Enter')
                    page.wait_for_timeout(1000)
                    posted = True

                # Wait for confirmation
                page.wait_for_timeout(5000)
                # If composer still visible, treat as non-posted.
                still_open = bool(page.query_selector('[role="dialog"] [contenteditable="true"]'))
                if still_open:
                    return {'success': False, 'error': 'Post composer still open after submit'}

                self.posts_today += 1

                logger.info('Post published to LinkedIn')
                return {'success': True, 'timestamp': datetime.now().isoformat()}

        except Exception as e:
            logger.error(f'Failed to post to LinkedIn: {e}')
            return {'success': False, 'error': str(e)}

    def process_approved_posts(self):
        """Process approved posts from /Approved/LinkedIn/"""
        try:
            approved_dir = self.vault_path / 'Approved' / 'LinkedIn'
            if not approved_dir.exists():
                return

            for post_file in approved_dir.glob('*.md'):
                content = post_file.read_text()

                # Extract post content
                if '## Post Content' in content:
                    post_content = content.split('## Post Content')[1].split('## Actions')[0].strip()
                    if not post_content:
                        logger.warning(f'Skipping empty LinkedIn approval file: {post_file.name}')
                        continue

                    # Post to LinkedIn
                    result = self.post_to_linkedin(post_content)

                    if result['success']:
                        # Move to done
                        done_file = self.vault_path / 'Done' / post_file.name
                        post_file.rename(done_file)
                        logger.info(f'Moved to done: {post_file.name}')
                    else:
                        logger.error(f'Failed to post: {result.get("error")}')

        except Exception as e:
            logger.error(f'Error processing approved posts: {e}')

if __name__ == '__main__':
    poster = LinkedInPoster()
    print('LinkedIn Poster initialized')
