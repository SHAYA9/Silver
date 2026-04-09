"""
File System Watcher - Monitors a drop folder for new files
"""
import os
import sys
import shutil
from pathlib import Path
from datetime import datetime

# Handle both direct execution and module import
try:
    from .base_watcher import BaseWatcher
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent))
    from base_watcher import BaseWatcher

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("Install required packages: pip install watchdog")
    exit(1)

class DropFolderHandler(FileSystemEventHandler):
    def __init__(self, vault_path: str, drop_folder: str = None):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.drop_folder = Path(drop_folder or os.getenv('DROP_FOLDER', './drop'))
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logger = __import__('logging').getLogger('FileSystemWatcher')

    def on_created(self, event):
        """Handle new file creation"""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Skip hidden files
        if source.name.startswith('.'):
            return

        try:
            # Copy file to needs_action
            dest = self.needs_action / f'FILE_{source.name}'
            shutil.copy2(source, dest)

            # Create metadata file
            self.create_metadata(source, dest)
            self.logger.info(f'Processed dropped file: {source.name}')
        except Exception as e:
            self.logger.error(f'Error processing file: {e}')

    def create_metadata(self, source: Path, dest: Path):
        """Create metadata markdown file"""
        meta_path = dest.with_suffix('.md')

        content = f'''---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size} bytes
created: {datetime.now().isoformat()}
priority: medium
status: pending
---

## File Dropped for Processing

**Original Name:** {source.name}
**Size:** {source.stat().st_size} bytes
**Received:** {datetime.now().isoformat()}

## File Location

`{dest}`

## Suggested Actions

- [ ] Review file contents
- [ ] Process according to type
- [ ] Archive after processing

---

*Created by File System Watcher*
'''

        meta_path.write_text(content)

class FileSystemWatcher(BaseWatcher):
    def __init__(self, vault_path: str, drop_folder: str = None):
        super().__init__(vault_path, check_interval=1)
        self.drop_folder = Path(drop_folder or os.getenv('DROP_FOLDER', './drop'))
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        self.observer = None

    def check_for_updates(self) -> list:
        """Not used in watchdog pattern"""
        return []

    def create_action_file(self, item) -> Path:
        """Not used in watchdog pattern"""
        return None

    def run(self):
        """Run file system watcher"""
        self.logger.info(f'Starting File System Watcher on {self.drop_folder}')

        handler = DropFolderHandler(self.vault_path, self.drop_folder)
        self.observer = Observer()
        self.observer.schedule(handler, str(self.drop_folder), recursive=False)
        self.observer.start()

        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            self.observer.stop()
        self.observer.join()

if __name__ == '__main__':
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    watcher = FileSystemWatcher(vault_path)
    watcher.run()
