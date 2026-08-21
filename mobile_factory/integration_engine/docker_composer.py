"""
Docker Integration Composer (v1.0.0)
Generates docker-compose.integration.yml orchestrating frontend, backend, ai-service, postgres, redis, and nginx.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import ProjectIntegrationModel


class DockerComposer:
    """Composer component orchestrating multi-container Docker integration environments."""

    def generate_docker_compose(self, integration_model: ProjectIntegrationModel) -> str:
        """
        Generates docker-compose.integration.yml content.

        Returns:
            YAML string representation.
        """
        name = integration_model.project_name.lower()

        return f"""version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: {name}-postgres
    environment:
      POSTGRES_DB: {name}_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    container_name: {name}-redis
    ports:
      - "6379:6379"

  backend:
    build:
      context: ./backend/{name}_api
      dockerfile: Dockerfile
    container_name: {name}-backend
    environment:
      - DATABASE_URL=postgresql://postgres:postgres_pass@postgres:5432/{name}_db
      - REDIS_URL=redis://redis:6379
      - JWT_SECRET=super_secret_jwt_key_12345_67890_production_secret
    ports:
      - "5000:80"
    depends_on:
      - postgres
      - redis

  ai-service:
    build:
      context: ./ai_service/{name}_agents
      dockerfile: Dockerfile
    container_name: {name}-ai-service
    environment:
      - ENVIRONMENT=Production
    ports:
      - "8000:8000"
    depends_on:
      - backend

  frontend:
    build:
      context: ./web/{name}_web
      dockerfile: Dockerfile
    container_name: {name}-frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
      - ai-service

volumes:
  postgres_data:

networks:
  default:
    name: {name}-network
"""
