"""
Master Project Generator (v1.0.0)
Coordinates Flutter, React, ASP.NET Core, and FastAPI platform generators based on ApplicationSpecification and GenerationStrategy.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.generation_strategy import GenerationStrategy
from mobile_factory.generation_engine.models import GeneratedProject, GeneratedArtifact
from mobile_factory.generation_engine.platform_generators.flutter_generator import FlutterApplicationGenerator
from mobile_factory.generation_engine.platform_generators.react_generator import ReactApplicationGenerator
from mobile_factory.generation_engine.platform_generators.dotnet_generator import DotNetBackendGenerator
from mobile_factory.generation_engine.platform_generators.fastapi_generator import FastAPIAIServiceGenerator


class MasterProjectGenerator:
    """Master generator orchestrating multi-platform project generation."""

    def __init__(
        self,
        flutter_gen: Optional[FlutterApplicationGenerator] = None,
        react_gen: Optional[ReactApplicationGenerator] = None,
        dotnet_gen: Optional[DotNetBackendGenerator] = None,
        fastapi_gen: Optional[FastAPIAIServiceGenerator] = None
    ) -> None:
        self.flutter_gen = flutter_gen or FlutterApplicationGenerator()
        self.react_gen = react_gen or ReactApplicationGenerator()
        self.dotnet_gen = dotnet_gen or DotNetBackendGenerator()
        self.fastapi_gen = fastapi_gen or FastAPIAIServiceGenerator()

    def generate_projects(
        self,
        spec: ApplicationSpecification,
        strategy: GenerationStrategy
    ) -> List[GeneratedProject]:
        """
        Generates cross-platform projects matching target platforms in strategy.

        Returns:
            List of GeneratedProject instances.
        """
        projects: List[GeneratedProject] = []

        for platform in strategy.target_platforms:
            if platform == "FLUTTER":
                projects.append(self.flutter_gen.generate_project(spec))
            elif platform == "REACT":
                projects.append(self.react_gen.generate_project(spec))
            elif platform == "DOTNET_BACKEND":
                projects.append(self.dotnet_gen.generate_project(spec))
            elif platform == "FASTAPI_AI":
                projects.append(self.fastapi_gen.generate_project(spec))

        # Add Docker infrastructure artifact to common project if multi-platform
        if len(projects) > 1:
            docker_content = f"""version: '3.8'
services:
  {spec.application_name.lower()}-backend:
    build: ./{projects[1].root_path if len(projects) > 1 else 'backend'}
    ports:
      - "5000:80"
"""
            infra_proj = GeneratedProject(
                project_name=f"{spec.application_name.lower()}_infrastructure",
                platform="COMMON",
                root_path="infrastructure",
                artifacts=[GeneratedArtifact(
                    relative_path="docker-compose.yml",
                    content=docker_content,
                    language="YAML",
                    platform="COMMON"
                )],
                dependencies=[]
            )
            projects.append(infra_proj)

        return projects
