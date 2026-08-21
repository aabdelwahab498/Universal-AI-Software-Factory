"""
Dart Code Generation Engine Facade (v1.0.0)
Orchestrates AST code generation, AST transformations, import resolution, code preservation, validation, and safe file writing.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.planning.models import TransformationPlan, ChangeStep
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.generation.models import (
    GenerationResult, GeneratedFile, CodeChange, ImportChange, GenerationWarning
)
from mobile_factory.generation.ast_generator import DartAstGenerator
from mobile_factory.generation.ast_transformer import AstTransformationEngine
from mobile_factory.generation.import_resolver import ImportResolver
from mobile_factory.generation.preservation_manager import CodePreservationManager
from mobile_factory.generation.safe_writer import SafeFileWriter
from mobile_factory.generation.validator import GenerationValidator
from mobile_factory.parsers.ast_nodes import ClassDeclaration, MethodDeclaration, InterfaceType, ImportDirective, CompilationUnit


class DartCodeGenerationEngine:
    """
    Facade: DartCodeGenerationEngine

    Responsibilities:
        Consumes TransformationPlan and SemanticProjectModel to produce GenerationResult structures.
        Executes programmatically controlled AST generation for classes, interfaces, and methods.
        Invokes ImportResolver, CodePreservationManager, GenerationValidator, and SafeFileWriter.
    """

    def __init__(
        self,
        ast_generator: Optional[DartAstGenerator] = None,
        ast_transformer: Optional[AstTransformationEngine] = None,
        import_resolver: Optional[ImportResolver] = None,
        preservation_manager: Optional[CodePreservationManager] = None,
        safe_writer: Optional[SafeFileWriter] = None,
        validator: Optional[GenerationValidator] = None
    ) -> None:
        self.ast_generator = ast_generator or DartAstGenerator()
        self.ast_transformer = ast_transformer or AstTransformationEngine()
        self.import_resolver = import_resolver or ImportResolver()
        self.preservation_manager = preservation_manager or CodePreservationManager()
        self.safe_writer = safe_writer or SafeFileWriter()
        self.validator = validator or GenerationValidator()

    def generate_code_for_plan(
        self,
        plan: TransformationPlan,
        semantic_model: SemanticProjectModel,
        workspace_root: Optional[Path] = None,
        dry_run: bool = True
    ) -> GenerationResult:
        """
        Executes AST code generation for a TransformationPlan.

        Args:
            plan: TransformationPlan specifying steps and target files.
            semantic_model: SemanticProjectModel providing class signatures.
            workspace_root: Path to project directory for safe file writing.
            dry_run: If True, previews generation without modifying disk.

        Returns:
            GenerationResult containing generated files and validation warnings.
        """
        generated_files: List[GeneratedFile] = []

        for step in plan.steps:
            for file_path in step.target_files:
                gen_file = self._generate_file_for_step(step, file_path, semantic_model)
                if gen_file:
                    generated_files.append(gen_file)

        # Validate generated files
        warnings = self.validator.validate_generated_files(generated_files)

        # Execute safe file writing (if workspace_root supplied)
        if workspace_root:
            self.safe_writer.write_files(workspace_root, generated_files, dry_run=dry_run)

        return GenerationResult(
            project_name=plan.project_name,
            generated_files=generated_files,
            warnings=warnings,
            confidence=plan.confidence,
            is_dry_run=dry_run
        )

    def _generate_file_for_step(
        self,
        step: ChangeStep,
        file_path: str,
        semantic_model: SemanticProjectModel
    ) -> Optional[GeneratedFile]:
        """Generates or modifies a GeneratedFile for a specific ChangeStep."""
        stem = Path(file_path).stem
        if stem.startswith("i_"):
            raw_name = stem[2:]
        elif stem.startswith("I") and len(stem) > 1 and stem[1].isupper():
            raw_name = stem[1:]
        else:
            raw_name = stem

        class_base = raw_name.replace("_", " ").title().replace(" ", "")

        if step.action_kind in ["CREATE_INTERFACE", "EXTRACT_INTERFACE"]:
            interface_name = "I" + class_base
            unit = self.ast_transformer.create_abstract_interface(
                interface_name,
                methods=[MethodDeclaration(name="execute", return_type=InterfaceType(name="Future<void>"))]
            )
            unit.directives.append(ImportDirective(uri="package:flutter/foundation.dart"))
            code = self.ast_generator.emit_compilation_unit(unit)

            return GeneratedFile(
                file_path=file_path,
                code_content=code,
                is_new_file=True,
                changes=[CodeChange(target_file=file_path, change_kind=step.action_kind, description=step.description)],
                imports=[ImportChange(uri="package:flutter/foundation.dart")]
            )

        elif step.action_kind in ["IMPLEMENT_INTERFACE", "REPLACE_CONCRETE_DEPENDENCY"]:
            class_name = class_base
            interface_name = "I" + class_base
            class_node = ClassDeclaration(name=class_name)
            class_node = self.ast_transformer.add_implements_interface(class_node, interface_name)

            unit = CompilationUnit()
            unit.directives.append(ImportDirective(uri="package:flutter/foundation.dart"))
            unit.declarations.append(class_node)
            code = self.ast_generator.emit_compilation_unit(unit)

            return GeneratedFile(
                file_path=file_path,
                code_content=code,
                is_new_file=False,
                changes=[CodeChange(target_file=file_path, change_kind=step.action_kind, description=step.description)],
                imports=[ImportChange(uri="package:flutter/foundation.dart")]
            )

        return None
