"""
Docker Generator (v0.19.0)
Generates multi-stage Dockerfiles and docker-compose configurations.
"""

from typing import Dict, Any, List, Optional


class DockerGenerator:
    """
    Generates Docker container specifications.
    """

    def generate_dockerfile(self, language: str = "python") -> str:
        """Generates Dockerfile text string."""
        lang = language.lower()
        if lang == "python":
            return """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV PYTHONPATH=/app
COPY . .
CMD ["python", "app/main.py"]
"""
        else:
            return """FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
CMD ["npm", "start"]
"""

    def generate_docker_compose(self) -> str:
        """Generates docker-compose.yml string."""
        return """version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_PASSWORD: secretpassword
"""
