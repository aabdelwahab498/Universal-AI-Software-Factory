"""
Mobile Factory AST Code Generation Package (v1.0.0)
Exposes DartCodeGenerationEngine, DartAstGenerator, AstTransformationEngine, ImportResolver,
CodePreservationManager, SafeFileWriter, GenerationValidator, and generation domain models.
"""

from __future__ import annotations

from mobile_factory.generation.models import (
    GeneratedNode,
    ImportChange,
    CodeChange,
    GeneratedFile,
    GenerationWarning,
    GenerationRequest,
    GenerationResult,
)
from mobile_factory.generation.ast_generator import DartAstGenerator
from mobile_factory.generation.ast_transformer import AstTransformationEngine
from mobile_factory.generation.import_resolver import ImportResolver
from mobile_factory.generation.preservation_manager import CodePreservationManager
from mobile_factory.generation.safe_writer import SafeFileWriter
from mobile_factory.generation.validator import GenerationValidator
from mobile_factory.generation.generation_engine import DartCodeGenerationEngine

__all__ = [
    "GeneratedNode",
    "ImportChange",
    "CodeChange",
    "GeneratedFile",
    "GenerationWarning",
    "GenerationRequest",
    "GenerationResult",
    "DartAstGenerator",
    "AstTransformationEngine",
    "ImportResolver",
    "CodePreservationManager",
    "SafeFileWriter",
    "GenerationValidator",
    "DartCodeGenerationEngine",
]
