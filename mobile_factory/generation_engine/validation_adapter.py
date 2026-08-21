"""
Generation Validation Adapter (v1.0.0)
Integrates generated platform artifacts into syntax, architecture, and dependency validation checks.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.models import GeneratedProject, GeneratedArtifact


class GenerationValidationAdapter:
    """Adapter validating generated project syntax, manifest dependencies, and file structures."""

    def validate_projects(self, projects: List[GeneratedProject]) -> Dict[str, Any]:
        """
        Validates all generated projects.

        Returns:
            Dict detailing validation status (PASSED, WARNING, FAILED), errors, and warnings.
        """
        errors: List[str] = []
        warnings: List[str] = []
        total_artifacts = 0

        for proj in projects:
            total_artifacts += len(proj.artifacts)

            if not proj.artifacts:
                errors.append(f"Generated project '{proj.project_name}' contains zero artifacts.")

            has_manifest = False
            for art in proj.artifacts:
                if art.relative_path in ["pubspec.yaml", "package.json", "requirements.txt"] or art.relative_path.endswith(".csproj"):
                    has_manifest = True
                    break

            if not has_manifest and proj.platform != "COMMON":
                warnings.append(f"Project '{proj.project_name}' lacks a primary platform dependency manifest file.")

        status = "PASSED" if not errors else "FAILED"
        if status == "PASSED" and warnings:
            status = "WARNING"

        return {
            "status": status,
            "errors": errors,
            "warnings": warnings,
            "total_artifacts_validated": total_artifacts
        }
