"""
Generation Strategy Engine (v1.0.0)
Analyzes ApplicationSpecification to output a tailored GenerationStrategy plan.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.models import GenerationStrategy


class GenerationStrategyEngine:
    """Strategy engine analyzing application specs to determine technology & architecture strategy."""

    def determine_strategy(self, spec: ApplicationSpecification) -> GenerationStrategy:
        """
        Determines the GenerationStrategy from an ApplicationSpecification.

        Returns:
            GenerationStrategy detailing architectures, database type, and integration points.
        """
        platforms = spec.target_platforms
        integrations: List[str] = []

        if "FLUTTER" in platforms and "DOTNET_BACKEND" in platforms:
            integrations.append("FLUTTER_TO_DOTNET_REST_API")
        if "REACT" in platforms and "DOTNET_BACKEND" in platforms:
            integrations.append("REACT_TO_DOTNET_REST_API")
        if "FASTAPI_AI" in platforms:
            integrations.append("AI_AGENT_SERVICE_INTEGRATION")

        frontend_arch = "FLUTTER_CLEAN_BLOC" if "FLUTTER" in platforms else "NONE"
        web_arch = "REACT_TYPESCRIPT_VITE" if "REACT" in platforms else "NONE"
        backend_arch = "ASPNET_CORE_CLEAN" if "DOTNET_BACKEND" in platforms else "NONE"
        ai_arch = "FASTAPI_AGENT_SERVICE" if "FASTAPI_AI" in platforms else "NONE"

        return GenerationStrategy(
            application_name=spec.application_name,
            target_platforms=platforms,
            frontend_architecture=frontend_arch,
            web_architecture=web_arch,
            backend_architecture=backend_arch,
            ai_architecture=ai_arch,
            database_type=spec.database_type,
            integration_points=integrations
        )
