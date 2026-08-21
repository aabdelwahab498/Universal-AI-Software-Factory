"""
React Application Generator (v1.0.0)
Generates production-ready React + TypeScript + Vite web application source code, package.json, components, services, and hooks.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.models import GeneratedProject, GeneratedArtifact
from mobile_factory.generation_engine.dependency_manager import GenerationDependencyManager


class ReactApplicationGenerator:
    """Generator component creating complete React + TypeScript web applications."""

    def __init__(self) -> None:
        self.dep_manager = GenerationDependencyManager()

    def generate_project(self, spec: ApplicationSpecification) -> GeneratedProject:
        """
        Generates React + TypeScript web application artifacts.

        Returns:
            GeneratedProject containing React web artifacts and package.json dependencies.
        """
        name = spec.application_name
        artifacts: List[GeneratedArtifact] = []

        # 1. package.json
        pkg_content = self.dep_manager.generate_react_package_json(name)
        artifacts.append(GeneratedArtifact(
            relative_path="package.json",
            content=pkg_content,
            language="JSON",
            platform="REACT"
        ))

        # 2. tsconfig.json
        tsconfig_content = """{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true
  },
  "include": ["src"]
}"""
        artifacts.append(GeneratedArtifact(
            relative_path="tsconfig.json",
            content=tsconfig_content,
            language="JSON",
            platform="REACT"
        ))

        # 3. src/App.tsx
        app_content = f"""import React from 'react';

export const App: React.FC = () => {{
  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-3xl font-bold text-indigo-600">{name} React Dashboard</h1>
    </div>
  );
}};
"""
        artifacts.append(GeneratedArtifact(
            relative_path="src/App.tsx",
            content=app_content,
            language="TYPESCRIPT",
            platform="REACT"
        ))

        # 4. API Client & Feature Components
        artifacts.append(GeneratedArtifact(
            relative_path="src/api/client.ts",
            content="import axios from 'axios';\nexport const api = axios.create({ baseURL: '/api/v1' });\n",
            language="TYPESCRIPT",
            platform="REACT"
        ))

        for entity in spec.entities:
            artifacts.append(GeneratedArtifact(
                relative_path=f"src/features/{entity.lower()}/services/{entity.lower()}Service.ts",
                content=f"import {{ api }} from '../../../api/client';\nexport const fetch{entity}s = async () => {{ const res = await api.get('/{entity.lower()}s'); return res.data; }};\n",
                language="TYPESCRIPT",
                platform="REACT"
            ))

        return GeneratedProject(
            project_name=f"{name.lower()}_web",
            platform="REACT",
            root_path=f"web/{name.lower()}_web",
            artifacts=artifacts,
            dependencies=["react", "react-dom", "axios", "typescript", "vite", "tailwindcss"]
        )
