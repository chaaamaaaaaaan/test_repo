"""
File system watcher for automatic note digitization.
"""

import os
import time
import shutil
from pathlib import Path
from typing import Callable, Optional
import yaml
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from core.converter import DigitalNote
from core.indexer import NoteIndexer


class NoteProcessingHandler(FileSystemEventHandler):
    """Handles file system events for the inbox folder."""

    def __init__(
        self,
        converter: DigitalNote,
        indexer: NoteIndexer,
        archive_path: str,
        supported_formats: list,
        callback: Optional[Callable] = None
    ):
        """
        Initialize the handler.

        Args:
            converter: DigitalNote instance for image conversion
            indexer: NoteIndexer instance for indexing
            archive_path: Path to move processed files
            supported_formats: List of supported file extensions
            callback: Optional callback function for status updates
        """
        super().__init__()
        self.converter = converter
        self.indexer = indexer
        self.archive_path = Path(archive_path)
        self.supported_formats = supported_formats
        self.callback = callback
        self.processing = set()  # Track files being processed

        # Ensure archive directory exists
        self.archive_path.mkdir(parents=True, exist_ok=True)

    def _log(self, message: str):
        """Log message to console and callback."""
        print(f"[Watcher] {message}")
        if self.callback:
            self.callback(message)

    def _is_supported_file(self, file_path: str) -> bool:
        """Check if file is a supported image format."""
        return Path(file_path).suffix.lower() in self.supported_formats

    def on_created(self, event: FileCreatedEvent):
        """Handle file creation events."""
        if event.is_directory:
            return

        file_path = event.src_path

        # Check if supported format
        if not self._is_supported_file(file_path):
            return

        # Avoid processing the same file multiple times
        if file_path in self.processing:
            return

        self.processing.add(file_path)

        try:
            # Wait a moment to ensure file is fully written
            time.sleep(0.5)

            self._log(f"New file detected: {Path(file_path).name}")

            # Process the file
            self._process_file(file_path)

        finally:
            self.processing.discard(file_path)

    def _process_file(self, file_path: str):
        """Process a single file: convert, index, and archive."""
        file_name = Path(file_path).name

        try:
            # Step 1: Convert image to Markdown
            self._log(f"Converting {file_name}...")
            result = self.converter.convert_image(file_path)

            if not result['metadata']['success']:
                self._log(f"Conversion failed for {file_name}: {result['metadata'].get('error', 'Unknown error')}")
                return

            markdown_text = result['markdown']
            self._log(f"Conversion successful: {len(markdown_text)} characters")

            # Step 2: Index the Markdown
            self._log(f"Indexing {file_name}...")
            metadata = result['metadata'].copy()
            metadata['original_path'] = file_path
            metadata['file_name'] = file_name

            doc_id = self.indexer.add_note(markdown_text, metadata)
            self._log(f"Indexed as: {doc_id}")

            # Step 3: Move to archive
            archive_file = self.archive_path / file_name

            # Handle duplicate names
            if archive_file.exists():
                base_name = archive_file.stem
                ext = archive_file.suffix
                counter = 1
                while archive_file.exists():
                    archive_file = self.archive_path / f"{base_name}_{counter}{ext}"
                    counter += 1

            shutil.move(file_path, archive_file)
            self._log(f"Archived to: {archive_file.name}")

            self._log(f"✓ Successfully processed {file_name}")

        except Exception as e:
            self._log(f"Error processing {file_name}: {str(e)}")


class FolderWatcher:
    """Watches a folder for new images and automatically processes them."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the folder watcher."""
        # Load configuration
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Initialize components
        self.converter = DigitalNote(config_path)
        self.indexer = NoteIndexer(config_path)

        # Get paths
        self.inbox_path = Path(self.config['paths']['inbox'])
        self.archive_path = Path(self.config['paths']['archive'])

        # Ensure directories exist
        self.inbox_path.mkdir(parents=True, exist_ok=True)
        self.archive_path.mkdir(parents=True, exist_ok=True)

        # Get supported formats
        self.supported_formats = self.config['processing']['supported_formats']

        # Initialize observer
        self.observer = None
        self.handler = None
        self.is_running = False

    def start(self, callback: Optional[Callable] = None):
        """Start watching the inbox folder."""
        if self.is_running:
            print("[Watcher] Already running")
            return

        print(f"[Watcher] Starting to watch: {self.inbox_path}")

        # Create event handler
        self.handler = NoteProcessingHandler(
            converter=self.converter,
            indexer=self.indexer,
            archive_path=str(self.archive_path),
            supported_formats=self.supported_formats,
            callback=callback
        )

        # Create and start observer
        self.observer = Observer()
        self.observer.schedule(
            self.handler,
            path=str(self.inbox_path),
            recursive=False
        )
        self.observer.start()
        self.is_running = True

        print(f"[Watcher] Watching for files: {', '.join(self.supported_formats)}")
        print(f"[Watcher] Archive location: {self.archive_path}")

    def stop(self):
        """Stop watching the inbox folder."""
        if not self.is_running:
            return

        print("[Watcher] Stopping...")
        if self.observer:
            self.observer.stop()
            self.observer.join()

        self.is_running = False
        print("[Watcher] Stopped")

    def process_existing_files(self):
        """Process any existing files in the inbox folder."""
        print("[Watcher] Processing existing files...")

        files = [
            f for f in self.inbox_path.iterdir()
            if f.is_file() and f.suffix.lower() in self.supported_formats
        ]

        if not files:
            print("[Watcher] No existing files to process")
            return

        print(f"[Watcher] Found {len(files)} file(s) to process")

        for file_path in files:
            self.handler._process_file(str(file_path))

        print("[Watcher] Finished processing existing files")


def main():
    """Run the watcher as a standalone service."""
    watcher = FolderWatcher()

    # Process any existing files first
    watcher.process_existing_files()

    # Start watching
    watcher.start()

    try:
        print("\n[Watcher] Press Ctrl+C to stop\n")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[Watcher] Received interrupt signal")
        watcher.stop()


if __name__ == "__main__":
    main()
