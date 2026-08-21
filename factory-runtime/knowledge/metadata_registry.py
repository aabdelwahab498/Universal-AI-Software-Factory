import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class FileMetadata:
    file_path: str
    doc_type: str
    symbol_count: int
    chunk_count: int
    last_indexed_time: float
    metadata: Dict[str, Any] = field(default_factory=dict)

class MetadataRegistry:
    """
    Central registry tracking file metadata, symbol index tables, and schemas.
    """
    def __init__(self):
        self._registry: Dict[str, FileMetadata] = {}
        self._symbol_table: Dict[str, List[str]] = {}  # symbol_name -> list of file_paths

    def register_file(self, file_meta: FileMetadata) -> None:
        self._registry[file_meta.file_path] = file_meta

    def register_symbol(self, symbol_name: str, file_path: str) -> None:
        if symbol_name not in self._symbol_table:
            self._symbol_table[symbol_name] = []
        if file_path not in self._symbol_table[symbol_name]:
            self._symbol_table[symbol_name].append(file_path)

    def get_file_metadata(self, file_path: str) -> Optional[FileMetadata]:
        return self._registry.get(file_path)

    def lookup_symbol_files(self, symbol_name: str) -> List[str]:
        return self._symbol_table.get(symbol_name, [])

    def unregister_file(self, file_path: str) -> None:
        self._registry.pop(file_path, None)
        for sym, files in list(self._symbol_table.items()):
            if file_path in files:
                files.remove(file_path)
                if not files:
                    self._symbol_table.pop(sym, None)
