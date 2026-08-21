"""
Infrastructure Code Generator (v1.0.0)
Generates DevOps and Infrastructure assets: Multi-stage Dockerfiles, Docker Compose,
Redis Config, Nginx reverse proxy config, Environment files, and Health Check scripts.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import GeneratedFile


class InfrastructureCodeGenerator:
    """
    Generates infrastructure, containerization, and deployment configurations.
    Implements Workstream 7: Infrastructure Generation.
    """

    def generate_infrastructure_assets(
        self,
        project_name: str,
        target_platforms: List[str]
    ) -> List[GeneratedFile]:
        """
        Generates full containerization and deployment configuration assets.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []

        # 1. Dockerfiles per platform
        if "ASPNET" in target_platforms:
            files.append(self._generate_aspnet_dockerfile())
        if "FASTAPI" in target_platforms:
            files.append(self._generate_fastapi_dockerfile())
        if "REACT" in target_platforms:
            files.append(self._generate_react_dockerfile())
        if "FLUTTER" in target_platforms:
            files.append(self._generate_flutter_dockerfile())

        # 2. Shared Container Assets
        files.append(self._generate_docker_compose(project_name, target_platforms))
        files.append(self._generate_nginx_config(target_platforms))
        files.append(self._generate_redis_config())
        files.append(self._generate_env_files(project_name))
        files.append(self._generate_health_check_script())

        return files

    def _generate_aspnet_dockerfile(self) -> GeneratedFile:
        content = """FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY ["*.csproj", "./"]
RUN dotnet restore
COPY . .
RUN dotnet publish -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS final
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 5000
ENV ASPNETCORE_URLS=http://+:5000
ENTRYPOINT ["dotnet", "WebAPI.dll"]
"""
        return GeneratedFile(
            path="infrastructure/docker/Dockerfile.aspnet",
            content=content.strip(),
            file_type="DOCKER",
            platform="INFRASTRUCTURE"
        )

    def _generate_fastapi_dockerfile(self) -> GeneratedFile:
        content = """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
        return GeneratedFile(
            path="infrastructure/docker/Dockerfile.fastapi",
            content=content.strip(),
            file_type="DOCKER",
            platform="INFRASTRUCTURE"
        )

    def _generate_react_dockerfile(self) -> GeneratedFile:
        content = """FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
        return GeneratedFile(
            path="infrastructure/docker/Dockerfile.react",
            content=content.strip(),
            file_type="DOCKER",
            platform="INFRASTRUCTURE"
        )

    def _generate_flutter_dockerfile(self) -> GeneratedFile:
        content = """FROM plugfox/flutter:3.16.0 AS build
WORKDIR /app
COPY pubspec.yaml ./
RUN flutter pub get
COPY . .
RUN flutter build web

FROM nginx:alpine
COPY --from=build /app/build/web /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
        return GeneratedFile(
            path="infrastructure/docker/Dockerfile.flutter",
            content=content.strip(),
            file_type="DOCKER",
            platform="INFRASTRUCTURE"
        )

    def _generate_docker_compose(self, project_name: str, target_platforms: List[str]) -> GeneratedFile:
        services = []

        services.append("""  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: factory_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgrespassword
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5""")

        services.append("""  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5""")

        if "ASPNET" in target_platforms:
            services.append("""  backend-api:
    build:
      context: .
      dockerfile: infrastructure/docker/Dockerfile.aspnet
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy""")

        if "FASTAPI" in target_platforms:
            services.append("""  ai-service:
    build:
      context: .
      dockerfile: infrastructure/docker/Dockerfile.fastapi
    ports:
      - "8000:8000"
    depends_on:
      redis:
        condition: service_healthy""")

        services_str = "\n\n".join(services)

        content = f"""version: '3.8'

services:
{services_str}
"""
        return GeneratedFile(
            path="docker-compose.yml",
            content=content.strip(),
            file_type="YAML",
            platform="INFRASTRUCTURE"
        )

    def _generate_nginx_config(self, target_platforms: List[str]) -> GeneratedFile:
        content = """server {
    listen 80;
    server_name localhost;

    location /api/v1/ {
        proxy_pass http://backend-api:5000/api/v1/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/v1/ai/ {
        proxy_pass http://ai-service:8000/api/v1/ai/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://frontend-web:80/;
        proxy_set_header Host $host;
    }
}
"""
        return GeneratedFile(
            path="infrastructure/nginx/nginx.conf",
            content=content.strip(),
            file_type="CONFIG",
            platform="INFRASTRUCTURE"
        )

    def _generate_redis_config(self) -> GeneratedFile:
        content = """bind 0.0.0.0
port 6379
protected-mode no
maxmemory 256mb
maxmemory-policy allkeys-lru
"""
        return GeneratedFile(
            path="infrastructure/redis/redis.conf",
            content=content.strip(),
            file_type="CONFIG",
            platform="INFRASTRUCTURE"
        )

    def _generate_env_files(self, project_name: str) -> GeneratedFile:
        content = f"""# {project_name} Environment Configuration
ENVIRONMENT=development
DATABASE_URL=Host=localhost;Database={project_name.lower()}_db;Username=postgres;Password=postgrespassword
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=SuperSecretKeyForFactory123456
API_BASE_URL=http://localhost:5000/api/v1
"""
        return GeneratedFile(
            path=".env.example",
            content=content.strip(),
            file_type="CONFIG",
            platform="INFRASTRUCTURE"
        )

    def _generate_health_check_script(self) -> GeneratedFile:
        content = """#!/bin/bash
echo "Performing container health checks..."
curl -f http://localhost:5000/swagger || exit 1
curl -f http://localhost:8000/health || exit 1
echo "All services healthy!"
"""
        return GeneratedFile(
            path="infrastructure/scripts/health_check.sh",
            content=content.strip(),
            file_type="CONFIG",
            platform="INFRASTRUCTURE"
        )
