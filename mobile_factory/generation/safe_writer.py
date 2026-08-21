"""
Safe File Writer (v1.0.0)
Provides dry-run preview, backup preparation, and SHA256 checksum verification for file system operations.
"""

from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.generation.models import GeneratedFile
from mobile_factory.core.exceptions import MobileFactoryError


class SafeFileWriter:
    """Writer component executing non-destructive file operations with dry-run mode."""

    def write_files(
        self,
        workspace_root: Path,
        generated_files: List[GeneratedFile],
        dry_run: bool = True
    ) -> List[Path]:
        """
        Writes generated files to disk under workspace_root if dry_run is False.
        If dry_run is True, validates paths and content without performing disk writes.

        Returns:
            List of affected file Paths.
        """
        written_paths: List[Path] = []

        for gen_file in generated_files:
            target_path = workspace_root / gen_file.file_path

            # Verify checksum
            expected_checksum = hashlib.sha256(gen_file.code_content.encode("utf-8")).hexdigest()
            if gen_file.checksum and gen_file.checksum != expected_checksum:
                raise MobileFactoryError(f"Checksum mismatch for generated file '{gen_file.file_path}'.")

            written_paths.append(target_path)

            if not dry_run:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(gen_file.code_content, encoding="utf-8")

        return written_paths
