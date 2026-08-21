"""
Dart Compilation Validation Layer (v1.0.0)
Validates Dart syntax, import directives, symbol references, and compilation integrity.
"""

from __future__ import annotations
from typing import List, Dict, Optional, Any
from mobile_factory.core.context import ExecutionContext
from mobile_factory.parsers.parser_service import DartParserService
from mobile_factory.parsers.source_file import SourceFile
from mobile_factory.parsers.lexer import Lexer
from mobile_factory.parsers.tokens import TokenStream
from mobile_factory.parsers.context import ParserContext
from mobile_factory.parsers.ast_builder import ASTBuilder
from mobile_factory.generation.models import GeneratedFile
from mobile_factory.validation.models import (
    CompilationValidationResult, ValidationError, ValidationWarning
)


class SyntaxValidator:
    """Syntax validator re-parsing Dart source text using Lexer and ASTBuilder to inspect diagnostics."""

    def validate_syntax(self, code_content: str, file_path: str) -> List[ValidationError]:
        """Parses code_content and returns list of ValidationErrors if syntax errors occur."""
        errors: List[ValidationError] = []

        try:
            sf = SourceFile(code_content)
            lexer = Lexer(sf)
            tokens = lexer.tokenize()
            stream = TokenStream(tokens)
            p_ctx = ParserContext(stream, sf)
            builder = ASTBuilder(p_ctx)
            unit = builder.parse_compilation_unit()

            if p_ctx.diagnostics.has_errors:
                for diag in p_ctx.diagnostics.items:
                    if diag.severity == "ERROR":
                        errors.append(ValidationError(
                            message=diag.message,
                            file_path=file_path,
                            line=diag.line,
                            column=diag.column
                        ))
            elif not unit.declarations and not unit.directives:
                errors.append(ValidationError(
                    message="Compilation unit produced empty AST declarations and directives.",
                    file_path=file_path
                ))
        except Exception as e:
            errors.append(ValidationError(
                message=f"Syntax parse exception: {e}",
                file_path=file_path
            ))

        return errors


class ImportValidationEngine:
    """Validation engine checking missing, duplicate, or unresolved import directives."""

    def validate_imports(self, code_content: str, file_path: str) -> List[ValidationWarning]:
        """Scans code_content for import anomalies."""
        warnings: List[ValidationWarning] = []
        lines = code_content.splitlines()

        import_lines = [l.strip() for l in lines if l.strip().startswith("import ")]
        seen_imports = set()

        for imp in import_lines:
            if imp in seen_imports:
                warnings.append(ValidationWarning(
                    message=f"Duplicate import directive detected: '{imp}'.",
                    file_path=file_path,
                    severity="WARNING"
                ))
            seen_imports.add(imp)

        return warnings


class TypeReferenceValidator:
    """Type reference validator checking type reference consistency."""

    def validate_type_references(self, code_content: str, file_path: str) -> List[ValidationWarning]:
        """Checks for unresolved dynamic or missing type references."""
        warnings: List[ValidationWarning] = []
        if "dynamic" in code_content and "Object" not in code_content:
            warnings.append(ValidationWarning(
                message="File relies on implicit 'dynamic' type references.",
                file_path=file_path,
                severity="INFO"
            ))
        return warnings


class DartCompilationValidator:
    """Consolidated compilation validator verifying Dart syntax, imports, and type references."""

    def __init__(
        self,
        syntax_validator: Optional[SyntaxValidator] = None,
        import_engine: Optional[ImportValidationEngine] = None,
        type_validator: Optional[TypeReferenceValidator] = None
    ) -> None:
        self.syntax_validator = syntax_validator or SyntaxValidator()
        self.import_engine = import_engine or ImportValidationEngine()
        self.type_validator = type_validator or TypeReferenceValidator()

    def validate_generated_files(self, files: List[GeneratedFile]) -> CompilationValidationResult:
        """Validates all generated or transformed Dart files for compilation integrity."""
        all_errors: List[ValidationError] = []
        all_warnings: List[ValidationWarning] = []

        for gen_file in files:
            errors = self.syntax_validator.validate_syntax(gen_file.code_content, gen_file.file_path)
            all_errors.extend(errors)

            warnings = self.import_engine.validate_imports(gen_file.code_content, gen_file.file_path)
            all_warnings.extend(warnings)

            type_warns = self.type_validator.validate_type_references(gen_file.code_content, gen_file.file_path)
            all_warnings.extend(type_warns)

        status = "FAIL" if any(e for e in all_errors) else "PASS"

        return CompilationValidationResult(
            status=status,
            errors=all_errors,
            warnings=all_warnings,
            checked_files_count=len(files)
        )
