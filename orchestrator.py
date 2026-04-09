"""
Master Orchestrator - Manages watchers, triggers Claude Code, monitors vault
"""
import os
import subprocess
import time
import json
import logging
from pathlib import Path
from datetime import datetime
from threading import Thread

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('Orchestrator')

class Orchestrator:
    def __init__(self, vault_path: str = None):
        self.vault_path = Path(vault_path or os.getenv('VAULT_PATH', './AI_Employee_Vault'))
        self.needs_action = self.vault_path / 'Needs_Action'
        self.processes = {}
        self.check_interval = 30
        self.processed_file = self.vault_path / 'Logs' / 'processed_emails.json'
        self.processed_emails = self._load_processed_emails()
        self.linkedin_generated_file = self.vault_path / 'Logs' / 'linkedin_generated.json'
        self.linkedin_generated_plans = self._load_linkedin_generated_plans()

    def _load_processed_emails(self):
        """Load processed emails from file"""
        try:
            if self.processed_file.exists():
                with open(self.processed_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('processed', []))
        except Exception as e:
            logger.error(f'Failed to load processed emails: {e}')
        return set()

    def _save_processed_emails(self):
        """Save processed emails to file"""
        try:
            self.processed_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.processed_file, 'w') as f:
                json.dump({'processed': list(self.processed_emails)}, f, indent=2)
        except Exception as e:
            logger.error(f'Failed to save processed emails: {e}')

    def _load_linkedin_generated_plans(self):
        """Load plan names already converted into LinkedIn approval requests."""
        try:
            if self.linkedin_generated_file.exists():
                with open(self.linkedin_generated_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('generated', []))
        except Exception as e:
            logger.error(f'Failed to load LinkedIn generated plans: {e}')
        return set()

    def _save_linkedin_generated_plans(self):
        """Persist generated LinkedIn approval plan names."""
        try:
            self.linkedin_generated_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.linkedin_generated_file, 'w') as f:
                json.dump({'generated': list(self.linkedin_generated_plans)}, f, indent=2)
        except Exception as e:
            logger.error(f'Failed to save LinkedIn generated plans: {e}')

    def start_watchers(self):
        """Start all watcher processes"""
        watchers = [
            ('gmail_watcher', 'python watchers/gmail_watcher.py'),
            ('whatsapp_watcher', 'python watchers/whatsapp_watcher.py'),
            ('filesystem_watcher', 'python watchers/filesystem_watcher.py'),
        ]

        for name, cmd in watchers:
            try:
                logger.info(f'Starting {name}...')
                proc = subprocess.Popen(
                    cmd.split(),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.processes[name] = proc
                logger.info(f'{name} started (PID: {proc.pid})')
            except Exception as e:
                logger.error(f'Failed to start {name}: {e}')

    def stop_watchers(self):
        """Stop all watcher processes"""
        for name, proc in self.processes.items():
            try:
                proc.terminate()
                proc.wait(timeout=5)
                logger.info(f'Stopped {name}')
            except Exception as e:
                logger.error(f'Failed to stop {name}: {e}')
                proc.kill()

    def check_health(self):
        """Check if watchers are still running"""
        dead_processes = []
        for name, proc in self.processes.items():
            if proc.poll() is not None:  # Process has exited
                dead_processes.append(name)
                logger.warning(f'{name} has crashed')

        # Restart dead processes
        for name in dead_processes:
            logger.info(f'Restarting {name}...')
            del self.processes[name]
            # Restart logic would go here

    def monitor_vault(self):
        """Monitor vault for new items and trigger Claude"""
        while True:
            try:
                # Check for new items in Needs_Action
                if self.needs_action.exists():
                    items = list(self.needs_action.glob('*.md'))

                    if items:
                        logger.info(f'Found {len(items)} items to process')

                        # Trigger Claude Code to process items
                        self.trigger_claude_processing()
                        self.generate_linkedin_approvals_from_plans()

                # Process approved LinkedIn posts
                self.process_approved_linkedin_posts()
                self.process_approved_actions()

                # Check health
                self.check_health()

            except Exception as e:
                logger.error(f'Error in vault monitoring: {e}')

            time.sleep(self.check_interval)

    def process_approved_linkedin_posts(self):
        """Process approved LinkedIn posts"""
        try:
            from linkedin_poster import LinkedInPoster

            poster = LinkedInPoster(str(self.vault_path))
            poster.process_approved_posts()
        except Exception as e:
            logger.error(f'Error processing LinkedIn posts: {e}')

    def generate_linkedin_approvals_from_plans(self):
        """Auto-generate LinkedIn approval requests from plan files."""
        try:
            from linkedin_poster import LinkedInPoster

            plans_dir = self.vault_path / 'Plans'
            if not plans_dir.exists():
                return

            poster = LinkedInPoster(str(self.vault_path))
            plan_files = sorted(plans_dir.glob('*.md'))
            generated_count = 0

            for plan_file in plan_files:
                plan_name = plan_file.name
                if plan_name in self.linkedin_generated_plans:
                    continue

                post_content = poster.generate_post_from_plan(plan_file)
                if not post_content:
                    continue

                approval_file = poster.create_approval_request(post_content, plan_name)
                if approval_file:
                    self.linkedin_generated_plans.add(plan_name)
                    generated_count += 1

            if generated_count > 0:
                self._save_linkedin_generated_plans()
                logger.info(f'Generated {generated_count} LinkedIn approval request(s)')
        except Exception as e:
            logger.error(f'Error generating LinkedIn approvals from plans: {e}')

    def process_approved_actions(self):
        """Process approved actions such as approved email items."""
        try:
            from process_approvals import ApprovalProcessor

            processor = ApprovalProcessor(str(self.vault_path))
            result = processor.process()
            if result.get('processed', 0) > 0:
                logger.info(f'Processed approved actions: {result}')
        except Exception as e:
            logger.error(f'Error processing approved actions: {e}')

    def send_approval_emails(self):
        """DISABLED - Email sending removed for security"""
        logger.critical('send_approval_emails is DISABLED - Email functionality removed')
        return

    def send_email(self, to: str, subject: str, body: str):
        """PERMANENTLY DISABLED - Email functionality removed"""
        logger.critical(f'EMAIL SEND BLOCKED: to={to}, subject={subject}')
        return False

    def trigger_claude_processing(self):
        """Process pending items and create plans"""
        try:
            logger.info('Processing items...')

            items = list(self.needs_action.glob('*.md'))
            plans_folder = self.vault_path / 'Plans'
            plans_folder.mkdir(exist_ok=True)

            for item_file in items:
                try:
                    # Skip if already processed
                    if item_file.name in self.processed_emails:
                        continue

                    # Read the item
                    content = item_file.read_text()

                    # Create a plan based on the item
                    plan_name = item_file.stem
                    plan_file = plans_folder / f'{plan_name}_PLAN.md'

                    # Only create plan if it doesn't exist
                    if not plan_file.exists():
                        # Generate plan content
                        plan_content = f"""# Action Plan: {plan_name}

## Source Item
{content}

## Analysis
This item requires the following actions:

## Recommended Actions
- [ ] Review the item details
- [ ] Determine priority level
- [ ] Assign to appropriate team member
- [ ] Set deadline
- [ ] Track progress

## Status
- Created: {datetime.now().isoformat()}
- Status: Pending Review
- Priority: High

## Next Steps
1. Review this plan
2. Move to Pending_Approval if action needed
3. Move to Done when completed
"""

                        # Save the plan
                        plan_file.write_text(plan_content)
                        logger.info(f'Created plan: {plan_file.name}')

                        # Mark as processed
                        self.processed_emails.add(item_file.name)
                        self._save_processed_emails()  # Persist to file

                except Exception as e:
                    logger.error(f'Failed to process item {item_file.name}: {e}')

            logger.info(f'Processed {len(items)} items')

        except Exception as e:
            logger.error(f'Failed to trigger processing: {e}')

    def auto_generate_emails(self):
        """DISABLED - Auto-generate and send emails for email items"""
        logger.info('auto_generate_emails is DISABLED - use manual approval workflow')
        return

    def run(self):
        """Main orchestrator loop"""
        logger.info('Starting AI Employee Orchestrator')
        logger.info(f'Vault path: {self.vault_path}')

        # Start watchers in background thread
        watcher_thread = Thread(target=self.start_watchers, daemon=True)
        watcher_thread.start()

        # Monitor vault in main thread
        try:
            self.monitor_vault()
        except KeyboardInterrupt:
            logger.info('Shutting down...')
            self.stop_watchers()

if __name__ == '__main__':
    orchestrator = Orchestrator()
    orchestrator.run()
