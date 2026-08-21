import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional

@dataclass
class IncrementalDiff:
    added: List[Path] = field(default_factory=list)
    modified: List[Path] = field(default_factory=list)
    deleted: List[Path] = field(default_factory=list)
    unchanged: List[Path] = field(default_factory=list)

class IncrementalIndexer:
    """
    Tracks SHA-256 file hashes to perform efficient incremental re-indexing.
    """
    def __init__(self):
        self._file_hashes: Dict[str, str] = {}

    def compute_file_hash(self, file_path: Path) -> str:
        if not file_path.exists():
            return ""
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()

    def get_incremental_diff(self, file_paths: List[Path]) -> IncrementalDiff:
        diff = IncrementalDiff()
        current_path_strs = set()

        for path in file_paths:
            path_str = str(path)
            current_path_strs.add(path_str)
            curr_hash = self.compute_file_hash(path)

            if path_str not in self._file_hashes:
                diff.added.append(path)
            elif self._file_hashes[path_str] != curr_hash:
                diff.modified.append(path)
            else:
                diff.unchanged.append(path)

        # Check deleted
        for old_path_str in list(self._file_hashes.keys()):
            if old_path_str not in current_path_strs:
                diff.deleted.append(Path(old_path_str))

        return diff

    def commit_indexing(self, file_paths: List[Path]) -> None:
        for path in file_paths:
            path_str = str(path)
            if path.exists():
                self._file_hashes[path_str] = self.compute_file_hash(path)
            else:
                self._file_hashes.pop(path_str, None)
