"""
Generation Domain Models (v1.0.0)
Defines strongly typed generated files, AST nodes, code changes, import changes, generation requests, results, and warnings.
"""

from __future__ import annotations
import hashlib
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class GeneratedNode:
    """Represents an AST node programmatically constructed for code generation."""
    node_type: str
    name: str
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generated node to dictionary."""
        return {
            "node_type": self.node_type,
            "name": self.name,
            "content": self.content,
            "metadata": self.metadata
        }


@dataclass
class ImportChange:
    """Represents an import directive addition or removal."""
    uri: str
    change_type: str = "ADD"  # ADD, REMOVE
    prefix: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Serializes import change to dictionary."""
        return {
            "uri": self.uri,
            "change_type": self.change_type,
            "prefix": self.prefix
        }


@dataclass
class CodeChange:
    """Represents a specific AST code change applied to a target file."""
    target_file: str
    change_kind: str  # CREATE_CLASS, ADD_METHOD, ADD_FIELD, UPDATE_IMPORTS, EXTRACT_INTERFACE
    description: str = ""
    change_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes code change to dictionary."""
        return {
            "change_id": self.change_id,
            "target_file": self.target_file,
            "change_kind": self.change_kind,
            "description": self.description
        }


@dataclass
class GeneratedFile:
    """Represents a generated or modified Dart source code file payload."""
    file_path: str
    code_content: str
    is_new_file: bool = False
    changes: List[CodeChange] = field(default_factory=list)
    imports: List[ImportChange] = field(default_factory=list)
    checksum: str = field(default_factory=str)

    def __post_init__(self) -> None:
        if not self.checksum and self.code_content:
            self.checksum = hashlib.sha256(self.code_content.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generated file to dictionary."""
        return {
            "file_path": self.file_path,
            "is_new_file": self.is_new_file,
            "checksum": self.checksum,
            "changes_count": len(self.changes),
            "changes": [c.to_dict() for c in self.changes],
            "imports": [i.to_dict() for i in self.imports],
            "content_preview": self.code_content[:200] + ("..." if len(self.code_content) > 200 else "")
        }


@dataclass
class GenerationWarning:
    """Represents a warning emitted during code generation."""
    message: str
    target_file: str = ""
    severity: str = "WARNING"
    warning_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generation warning to dictionary."""
        return {
            "warning_id": self.warning_id,
            "message": self.message,
            "target_file": self.target_file,
            "severity": self.severity
        }


@dataclass
class GenerationRequest:
    """Represents a request sent to DartCodeGenerationEngine to execute a transformation plan."""
    plan_id: str
    project_name: str
    dry_run: bool = True
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes request to dictionary."""
        return {
            "request_id": self.request_id,
            "plan_id": self.plan_id,
            "project_name": self.project_name,
            "dry_run": self.dry_run
        }


@dataclass
class GenerationResult:
    """Represents the complete output emitted by DartCodeGenerationEngine."""
    project_name: str
    generated_files: List[GeneratedFile] = field(default_factory=list)
    warnings: List[GenerationWarning] = field(default_factory=list)
    confidence: float = 1.0
    is_dry_run: bool = True
    result_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generation result to dictionary."""
        return {
            "result_id": self.result_id,
            "project_name": self.project_name,
            "is_dry_run": self.is_dry_run,
            "confidence": round(self.confidence, 4),
            "timestamp": self.timestamp,
            "generated_files_count": len(self.generated_files),
            "generated_files": [f.to_dict() for f in self.generated_files],
            "warnings_count": len(self.warnings),
            "warnings": [w.to_dict() for w in self.warnings]
        }
