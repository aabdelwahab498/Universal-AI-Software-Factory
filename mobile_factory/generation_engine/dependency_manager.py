"""
Generation Dependency Manager (v1.0.0)
Generates platform-specific manifest files: pubspec.yaml (Flutter), package.json (React), .csproj (.NET), requirements.txt (Python).
"""

from __future__ import annotations
from typing import Dict, Any, List


class GenerationDependencyManager:
    """Dependency manager creating platform manifest files."""

    def generate_flutter_pubspec(self, project_name: str) -> str:
        """Generates Flutter pubspec.yaml content."""
        return f"""name: {project_name.lower()}_app
description: {project_name} Flutter Clean Architecture Mobile Application
version: 1.0.0+1
environment:
  sdk: '>=3.0.0 <4.0.0'
  flutter: '>=3.10.0'

dependencies:
  flutter:
    sdk: flutter
  flutter_bloc: ^8.1.3
  equatable: ^2.0.5
  http: ^1.1.0
  dio: ^5.3.2

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^2.0.0

flutter:
  uses-material-design: true
"""

    def generate_react_package_json(self, project_name: str) -> str:
        """Generates React package.json content."""
        return f"""{{
  "name": "{project_name.lower()}-web",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {{
    "dev": "vite",
    "build": "tsc && vite build",
    "lint": "eslint . --ext ts,tsx",
    "preview": "vite preview"
  }},
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "axios": "^1.5.0",
    "lucide-react": "^0.279.0"
  }},
  "devDependencies": {{
    "@types/react": "^18.2.15",
    "@types/react-dom": "^18.2.7",
    "@vitejs/plugin-react": "^4.0.3",
    "typescript": "^5.0.2",
    "vite": "^4.4.5",
    "tailwindcss": "^3.3.3",
    "autoprefixer": "^10.4.14",
    "postcss": "^8.4.27"
  }}
}}"""

    def generate_dotnet_csproj(self, project_name: str) -> str:
        """Generates ASP.NET Core .csproj content."""
        return f"""<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <RootNamespace>{project_name}.API</RootNamespace>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.EntityFrameworkCore" Version="8.0.0" />
    <PackageReference Include="Npgsql.EntityFrameworkCore.PostgreSQL" Version="8.0.0" />
    <PackageReference Include="Microsoft.AspNetCore.Authentication.JwtBearer" Version="8.0.0" />
    <PackageReference Include="Swashbuckle.AspNetCore" Version="6.5.0" />
  </ItemGroup>
</Project>"""

    def generate_python_requirements(self) -> str:
        """Generates Python requirements.txt content."""
        return """fastapi>=0.100.0
uvicorn[standard]>=0.22.0
pydantic>=2.0.0
langchain>=0.0.250
openai>=0.27.8
httpx>=0.24.1
pytest>=7.4.0
"""
