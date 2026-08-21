"""
Generation Session (v0.19.0)
Generation session tracking, generated file manifest store, and lifecycle state.
"""

import time
import uuid
from typing import Dict, Any, List, Optional


class GenerationSession:
    """
    Manages active code generation session lifecycle.
    """

    def __init__(self, session_id: Optional[str] = None):
        self.session_id: str = session_id or f"GEN-{uuid.uuid4().hex[:8].upper()}"
        self.created_at: float = time.time()
        self.generated_files: Dict[str, str] = {}  # relative path -> content

    def add_generated_file(self, file_path: str, content: str):
        """Adds a generated file entry to the session manifest."""
        self.generated_files[file_path] = content

    def get_manifest(self) -> Dict[str, Any]:
        """Returns session summary manifest."""
        return {
            "session_id": self.session_id,
            "total_files": len(self.generated_files),
            "file_paths": list(self.generated_files.keys()),
            "created_at": self.created_at
        }
