# factory-runtime/hardening/cicd_integrator.py
"""CI/CD Integration Foundation - Workflow & Container Automation Generator."""

from __future__ import annotations
import os
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field
from workspace.workspace_manager import ProjectWorkspaceManager, ProjectWorkspace


@dataclass
class CICDManifests:
    github_workflow_path: str
    gitlab_ci_path: str
    dockerfile_path: str
    docker_compose_path: str
    deploy_script_path: str

    def to_dict(self) -> Dict[str, str]:
        return {
            "github_workflow_path": self.github_workflow_path,
            "gitlab_ci_path": self.gitlab_ci_path,
            "dockerfile_path": self.dockerfile_path,
            "docker_compose_path": self.docker_compose_path,
            "deploy_script_path": self.deploy_script_path
        }


class CICDIntegrator:
    """Generates standard CI/CD pipeline manifests and deployment automation scripts for project workspaces."""

    def __init__(self, workspace_manager: Optional[ProjectWorkspaceManager] = None) -> None:
        self.workspace_manager = workspace_manager or ProjectWorkspaceManager()

    def generate_pipeline_manifests(self, project_id: str, project_name: str) -> CICDManifests:
        ws: ProjectWorkspace = self.workspace_manager.get_or_create_workspace(project_id)

        # 1. GitHub Actions Workflow
        github_content = f'''name: CI/CD Pipeline for {project_name}

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
      - name: Run Tests
        run: python -m unittest discover -s src
'''
        gh_path = ws.fs.create_file(".github/workflows/ci.yml", github_content)

        # 2. GitLab CI Configuration
        gitlab_content = f'''image: python:3.11-slim

stages:
  - test
  - build
  - deploy

run_tests:
  stage: test
  script:
    - python -m unittest discover -s src

docker_build:
  stage: build
  script:
    - echo "Building Docker image for {project_name}"
'''
        gl_path = ws.fs.create_file(".gitlab-ci.yml", gitlab_content)

        # 3. Dockerfile & Docker Compose
        df_path = ws.fs.create_file("Dockerfile", "FROM python:3.11-slim\nWORKDIR /app\nCOPY src/ /app/src/\nCMD [\"python\", \"src/main.py\"]\n")
        dc_path = ws.fs.create_file("docker-compose.yml", f"version: '3.8'\nservices:\n  {project_id}:\n    build: .\n    ports:\n      - '8000:8000'\n")

        # 4. Deployment Script
        deploy_script = f'''#!/usr/bin/env bash
echo "Deploying {project_name} to Production..."
docker compose up -d --build
echo "Deployment Complete!"
'''
        dep_path = ws.fs.create_file("deploy.sh", deploy_script)

        return CICDManifests(
            github_workflow_path=gh_path,
            gitlab_ci_path=gl_path,
            dockerfile_path=df_path,
            docker_compose_path=dc_path,
            deploy_script_path=dep_path
        )
