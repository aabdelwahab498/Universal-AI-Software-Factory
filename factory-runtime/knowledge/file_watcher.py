from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Any, List, Callable, Optional

@dataclass
class FileChangeEvent:
    change_type: str  # created, modified, deleted, renamed
    file_path: Path
    old_path: Optional[Path] = None

class FileWatcher:
    """
    Monitors workspace paths for file changes and triggers incremental indexing hooks.
    """
    def __init__(self):
        self._watch_paths: List[Path] = []
        self._callbacks: List[Callable[[FileChangeEvent], None]] = []

    def add_watch_path(self, path: Path) -> None:
        if path not in self._watch_paths:
            self._watch_paths.append(path)

    def register_callback(self, callback: Callable[[FileChangeEvent], None]) -> None:
        self._callbacks.append(callback)

    def notify_change(self, change_event: FileChangeEvent) -> None:
        for cb in self._callbacks:
            try:
                cb(change_event)
            except Exception:
                pass
