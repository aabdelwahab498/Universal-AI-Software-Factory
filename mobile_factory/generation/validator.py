"""
Generation Validation Hook (v1.0.0)
Validates generated Dart code by re-parsing with DartParserService to confirm AST validity and syntax consistency.
"""

from __future__ import annotations
from typing import List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.parsers.parser_service import DartParserService
from mobile_factory.generation.models import GeneratedFile, GenerationWarning


class GenerationValidator:
    """Validation hook inspecting generated source code for AST syntax correctness."""

    def __init__(self, parser_service: Optional[DartParserService] = None) -> None:
        self.parser_service = parser_service or DartParserService()

    def validate_generated_files(
        self,
        generated_files: List[GeneratedFile]
    ) -> List[GenerationWarning]:
        """Re-parses all generated file contents and returns list of GenerationWarnings if syntax errors occur."""
        warnings: List[GenerationWarning] = []
        ctx = ExecutionContext()

        for gen_file in generated_files:
            try:
                unit_dict = self.parser_service.parse_source(gen_file.code_content, ctx)
                if not unit_dict or "declarations" not in unit_dict:
                    warnings.append(GenerationWarning(
                        message=f"Generated code in '{gen_file.file_path}' produced an empty AST declaration set.",
                        target_file=gen_file.file_path,
                        severity="WARNING"
                    ))
            except Exception as e:
                warnings.append(GenerationWarning(
                    message=f"Syntax parse failure in generated code for '{gen_file.file_path}': {e}",
                    target_file=gen_file.file_path,
                    severity="ERROR"
                ))

        return warnings
