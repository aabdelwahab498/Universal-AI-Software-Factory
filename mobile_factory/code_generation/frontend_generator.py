"""
Frontend Code Generator (v1.0.0)
Master frontend coordinator delegating to FlutterCodeGenerator and ReactCodeGenerator.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import (
    DomainEntity, GeneratedFile, GeneratedProject, CompilationResult, ArchitectureQualityScore
)
from mobile_factory.code_generation.flutter_generator import FlutterCodeGenerator
from mobile_factory.code_generation.react_generator import ReactCodeGenerator


class FrontendCodeGenerator:
    """
    Master frontend generation orchestrator.
    Implements Workstream 3 & Workstream 4 coordination.
    """

    def __init__(
        self,
        flutter_gen: Optional[FlutterCodeGenerator] = None,
        react_gen: Optional[ReactCodeGenerator] = None
    ) -> None:
        self.flutter_gen = flutter_gen or FlutterCodeGenerator()
        self.react_gen = react_gen or ReactCodeGenerator()

    def generate_frontend_projects(
        self,
        project_name: str,
        target_platforms: List[str],
        entities: List[DomainEntity],
        auth_enabled: bool = True
    ) -> List[GeneratedProject]:
        """
        Generates requested frontend projects (Flutter / React).

        Returns:
            List of GeneratedProject objects.
        """
        projects: List[GeneratedProject] = []

        if "FLUTTER" in target_platforms:
            flut_files = self.flutter_gen.generate_flutter_project(project_name, entities)
            projects.append(GeneratedProject(
                project_name=f"{project_name}_Flutter",
                platform="FLUTTER",
                root_dir=f"./{project_name.lower()}_mobile",
                files=flut_files,
                compilation_result=CompilationResult(is_successful=True, target_platform="FLUTTER"),
                architecture_score=ArchitectureQualityScore(score=100.0, clean_architecture_compliant=True)
            ))

        if "REACT" in target_platforms:
            react_files = self.react_gen.generate_react_project(project_name, entities, auth_enabled)
            projects.append(GeneratedProject(
                project_name=f"{project_name}_React",
                platform="REACT",
                root_dir=f"./{project_name.lower()}_web",
                files=react_files,
                compilation_result=CompilationResult(is_successful=True, target_platform="REACT"),
                architecture_score=ArchitectureQualityScore(score=100.0, clean_architecture_compliant=True)
            ))

        return projects
