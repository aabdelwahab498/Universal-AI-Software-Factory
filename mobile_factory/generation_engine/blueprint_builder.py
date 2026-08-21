"""
Application Blueprint Builder (v1.0.0)
Generates ApplicationBlueprint master structures from ApplicationSpecification and GenerationStrategy.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.generation_strategy import GenerationStrategy
from mobile_factory.generation_engine.models import ApplicationBlueprint


class ApplicationBlueprintBuilder:
    """Blueprint builder mapping architecture requirements into structural application blueprints."""

    def build_blueprint(
        self,
        spec: ApplicationSpecification,
        strategy: GenerationStrategy
    ) -> ApplicationBlueprint:
        """
        Constructs an ApplicationBlueprint detailing project tree, modules, layers, and configs.

        Returns:
            ApplicationBlueprint detailing complete multi-project layout.
        """
        tree: Dict[str, Any] = {"application_name": spec.application_name, "projects": {}}
        deps: Dict[str, List[str]] = {}
        layers = ["DOMAIN", "DATA", "PRESENTATION", "INFRASTRUCTURE", "API"]
        modules = spec.features

        for platform in strategy.target_platforms:
            if platform == "FLUTTER":
                tree["projects"]["mobile"] = "flutter_app"
                deps["FLUTTER"] = ["flutter_bloc", "equatable", "http", "dio"]
            elif platform == "REACT":
                tree["projects"]["web"] = "react_ts_app"
                deps["REACT"] = ["react", "react-dom", "axios", "tailwindcss", "typescript"]
            elif platform == "DOTNET_BACKEND":
                tree["projects"]["backend"] = "aspnet_core_api"
                deps["DOTNET_BACKEND"] = ["Microsoft.EntityFrameworkCore", "Npgsql.EntityFrameworkCore.PostgreSQL", "System.IdentityModel.Tokens.Jwt"]
            elif platform == "FASTAPI_AI":
                tree["projects"]["ai_service"] = "fastapi_agents"
                deps["FASTAPI_AI"] = ["fastapi", "uvicorn", "pydantic", "langchain", "openai"]

        tree["projects"]["infrastructure"] = "docker-compose.yml"

        api_contracts = [
            {
                "endpoint": f"/api/v1/{entity.lower()}s",
                "entity": entity,
                "methods": ["GET", "POST", "PUT", "DELETE"]
            }
            for entity in spec.entities
        ]

        env_config = {
            "DATABASE_URL": f"postgresql://postgres:password@localhost:5432/{spec.application_name.lower()}_db",
            "JWT_SECRET": "super_secret_jwt_key_12345",
            "API_VERSION": "v1.0.0"
        }

        return ApplicationBlueprint(
            application_name=spec.application_name,
            project_tree=tree,
            modules=modules,
            layers=layers,
            dependencies=deps,
            api_contracts=api_contracts,
            environment_config=env_config
        )
