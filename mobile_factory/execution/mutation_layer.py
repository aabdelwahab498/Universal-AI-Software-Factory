"""
Safe File Mutation Layer (v1.0.0)
Executes non-destructive, atomic file modifications with SHA256 checksum verification.
"""

from __future__ import annotations
import hashlib
import tempfile
from pathlib import Path
from typing import List, Dict, Optional
from mobile_factory.generation.models import GeneratedFile
from mobile_factory.core.exceptions import MobileFactoryError


class AtomicFileWriter:
    """Writer component executing atomic writes via temporary files and rename operations."""

    def write_atomic(self, target_path: Path, content: str) -> None:
        """Writes content to temporary file and atomically renames it to target_path."""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        temp_dir = target_path.parent

        with tempfile.NamedTemporaryFile("w", dir=temp_dir, delete=False, encoding="utf-8") as tf:
            tf.write(content)
            temp_name = tf.name

        # Atomically replace target path
        Path(temp_name).replace(target_path)


class ChangeApplier:
    """Applier applying generated file content changes to workspace root."""

    def __init__(self, atomic_writer: Optional[AtomicFileWriter] = None) -> None:
        self.atomic_writer = atomic_writer or AtomicFileWriter()

    def apply_file_changes(self, workspace_root: Path, generated_files: List[GeneratedFile]) -> List[str]:
        """Applies changes from generated_files atomically with SHA256 checksum checks."""
        applied_paths: List[str] = []

        for gen_file in generated_files:
            target_path = workspace_root / gen_file.file_path

            # Verify checksum before writing
            expected_checksum = hashlib.sha256(gen_file.code_content.encode("utf-8")).hexdigest()
            if gen_file.checksum and gen_file.checksum != expected_checksum:
                raise MobileFactoryError(f"Checksum mismatch for file '{gen_file.file_path}'. Atomic write aborted.")

            self.atomic_writer.write_atomic(target_path, gen_file.code_content)
            applied_paths.append(gen_file.file_path)

        return applied_paths


class SafeTransformationWriter:
    """Safe transformation writer coordinating AtomicFileWriter and ChangeApplier."""

    def __init__(self, change_applier: Optional[ChangeApplier] = None) -> None:
        self.change_applier = change_applier or ChangeApplier()

    def apply_transformation(self, workspace_root: Path, generated_files: List[GeneratedFile]) -> List[str]:
        """Applies transformation file changes atomically."""
        return self.change_applier.apply_file_changes(workspace_root, generated_files)
