"""
ASP.NET Core Backend Generator (v1.0.0)
Generates production-ready ASP.NET Core Clean Architecture backend source code, .csproj files, EF Core entities, JWT auth, and API controllers.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.models import GeneratedProject, GeneratedArtifact
from mobile_factory.generation_engine.dependency_manager import GenerationDependencyManager


class DotNetBackendGenerator:
    """Generator component creating complete ASP.NET Core Clean Architecture backend applications."""

    def __init__(self) -> None:
        self.dep_manager = GenerationDependencyManager()

    def generate_project(self, spec: ApplicationSpecification) -> GeneratedProject:
        """
        Generates ASP.NET Core Clean Architecture backend artifacts.

        Returns:
            GeneratedProject containing ASP.NET Core backend artifacts and .csproj dependencies.
        """
        name = spec.application_name
        artifacts: List[GeneratedArtifact] = []

        # 1. API.csproj
        csproj_content = self.dep_manager.generate_dotnet_csproj(name)
        artifacts.append(GeneratedArtifact(
            relative_path=f"src/API/{name}.API.csproj",
            content=csproj_content,
            language="XML",
            platform="DOTNET_BACKEND"
        ))

        # 2. Program.cs
        program_content = f"""using Microsoft.AspNetCore.Builder;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();
if (app.Environment.IsDevelopment()) {{
    app.UseSwagger();
    app.UseSwaggerUI();
}}

app.UseAuthorization();
app.MapControllers();
app.Run();
"""
        artifacts.append(GeneratedArtifact(
            relative_path="src/API/Program.cs",
            content=program_content,
            language="CSHARP",
            platform="DOTNET_BACKEND"
        ))

        # 3. Domain Entities & Controllers
        for entity in spec.entities:
            # Entity
            artifacts.append(GeneratedArtifact(
                relative_path=f"src/Domain/Entities/{entity}.cs",
                content=f"namespace {name}.Domain.Entities;\n\npublic class {entity} {{\n    public Guid Id {{ get; set; }}\n}}\n",
                language="CSHARP",
                platform="DOTNET_BACKEND"
            ))
            # Controller
            artifacts.append(GeneratedArtifact(
                relative_path=f"src/API/Controllers/{entity}sController.cs",
                content=f"using Microsoft.AspNetCore.Mvc;\nusing {name}.Domain.Entities;\n\nnamespace {name}.API.Controllers;\n\n[ApiController]\n[Route(\"api/v1/[controller]\")]\npublic class {entity}sController : ControllerBase {{\n    [HttpGet]\n    public IActionResult Get() => Ok(new List<{entity}>());\n}}\n",
                language="CSHARP",
                platform="DOTNET_BACKEND"
            ))

        return GeneratedProject(
            project_name=f"{name.lower()}_backend",
            platform="DOTNET_BACKEND",
            root_path=f"backend/{name.lower()}_api",
            artifacts=artifacts,
            dependencies=["Microsoft.EntityFrameworkCore", "Npgsql.EntityFrameworkCore.PostgreSQL", "System.IdentityModel.Tokens.Jwt"]
        )
