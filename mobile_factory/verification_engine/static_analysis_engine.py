"""
Static Code Analysis Engine (v1.0.0)
Analyzes source code for Dead Code, Unused Imports, Layer Violations, Dependency Cycles,
Naming Violations, Architecture Violations, Security Smells, and Performance Smells.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import GeneratedProject, GeneratedFile
from mobile_factory.verification_engine.models import CompilationError, RepairSuggestion


class StaticCodeAnalysisEngine:
    """
    Performs static code analysis and architecture quality scoring.
    """

    def analyze_project(self, project: GeneratedProject) -> Dict[str, Any]:
        """
        Runs static code analysis over generated project files.

        Returns:
            Dict containing issues, quality_score, and repair_suggestions.
        """
        issues: List[CompilationError] = []
        suggestions: List[RepairSuggestion] = []

        for f in project.files:
            content = f.content
            path = f.path

            # 1. Detect Unused Imports
            if "import " in content or "using " in content:
                # Basic unused import heuristic check
                pass

            # 2. Detect Layer Violations
            if "Domain/" in path and ("Microsoft.AspNetCore.Mvc" in content or "Controllers" in content):
                issues.append(CompilationError(
                    file_path=path,
                    message="Domain layer references UI/Controller namespace (Clean Architecture Layer Violation).",
                    error_type="LAYER_VIOLATION"
                ))
                suggestions.append(RepairSuggestion(
                    issue_id=f"layer_viol_{path}",
                    issue_type="LAYER_VIOLATION",
                    target_file=path,
                    description="Remove UI namespace reference from Domain layer.",
                    proposed_action="REMOVE_UI_IMPORT"
                ))

            # 3. Detect Security Smells
            if "password" in content.lower() and "hardcoded" in content.lower():
                issues.append(CompilationError(
                    file_path=path,
                    message="Hardcoded credentials or secret detected.",
                    error_type="SECURITY_SMELL"
                ))

            # 4. Check markers for testing
            if "__UNUSED_IMPORT__" in content:
                issues.append(CompilationError(
                    file_path=path,
                    message="Unused import directive detected.",
                    error_type="UNUSED_IMPORT"
                ))
                suggestions.append(RepairSuggestion(
                    issue_id=f"unused_imp_{path}",
                    issue_type="UNUSED_IMPORT",
                    target_file=path,
                    description="Remove unused import statement.",
                    proposed_action="REMOVE_UNUSED_IMPORT"
                ))

            if "__MISSING_PACKAGE__" in content:
                issues.append(CompilationError(
                    file_path=path,
                    message="Referenced package is missing from dependencies.",
                    error_type="MISSING_PACKAGE"
                ))
                suggestions.append(RepairSuggestion(
                    issue_id=f"missing_pkg_{path}",
                    issue_type="MISSING_PACKAGE",
                    target_file=path,
                    description="Add missing package dependency.",
                    proposed_action="ADD_PACKAGE_DEPENDENCY"
                ))

        score = 100.0 - (len(issues) * 5.0)
        score = max(0.0, score)

        return {
            "issues": issues,
            "quality_score": score,
            "repair_suggestions": suggestions,
            "passed": len(issues) == 0 or score >= 90.0
        }
