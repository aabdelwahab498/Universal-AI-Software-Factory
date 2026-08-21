"""
Environment Configuration Builder (v1.0.0)
Generates unified .env and .env.example configuration files connecting frontend, backend, AI services, PostgreSQL, Redis, and JWT secrets.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import EnvironmentVariable, ProjectIntegrationModel


class EnvironmentBuilder:
    """Builder component generating environment configuration files."""

    def build_environment(self, integration_model: ProjectIntegrationModel) -> Dict[str, str]:
        """
        Generates .env and .env.example contents.

        Returns:
            Dict mapping relative file paths to file contents.
        """
        name = integration_model.project_name.lower()

        env_vars = [
            EnvironmentVariable("FRONTEND_URL", "http://localhost:3000", "React / Web frontend URL"),
            EnvironmentVariable("BACKEND_URL", "http://localhost:5000", "ASP.NET Core API backend URL"),
            EnvironmentVariable("AI_SERVICE_URL", "http://localhost:8000", "Python FastAPI AI agent service URL"),
            EnvironmentVariable("DATABASE_URL", f"postgresql://postgres:postgres_pass@localhost:5432/{name}_db", "PostgreSQL database connection string"),
            EnvironmentVariable("REDIS_URL", "redis://localhost:6379", "Redis cache connection string"),
            EnvironmentVariable("JWT_SECRET", "super_secret_jwt_key_12345_67890_production_secret", "JWT token signing key", is_secret=True),
            EnvironmentVariable("ENVIRONMENT", "Development", "Deployment environment status")
        ]

        env_lines = [f"{v.key}={v.value}" for v in env_vars]
        env_example_lines = [f"{v.key}={'***' if v.is_secret else v.value}" for v in env_vars]

        return {
            ".env": "\n".join(env_lines) + "\n",
            ".env.example": "\n".join(env_example_lines) + "\n"
        }
