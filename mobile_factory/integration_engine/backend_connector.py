"""
Backend Connector Generator (v1.0.0)
Generates ASP.NET Core Clean Architecture API controllers, DTO contracts, JWT authentication, CORS, and Swagger middleware.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import APIContract


class BackendConnectorGenerator:
    """Generator component creating ASP.NET Core backend API controllers and integration middleware."""

    def generate_dotnet_connectors(self, project_name: str, contracts: List[APIContract]) -> Dict[str, str]:
        """
        Generates ASP.NET Core API controllers, DTO contracts, and auth/CORS config files.

        Returns:
            Dict mapping relative file paths to generated source code strings.
        """
        files: Dict[str, str] = {}

        # 1. CORS & JWT Middleware Configuration snippet
        files["src/API/Configuration/CorsAndJwtConfig.cs"] = f"""using System.Text;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;

namespace {project_name}.API.Configuration;

public static class CorsAndJwtConfig {{
    public static IServiceCollection AddIntegrationSecurity(this IServiceCollection services, IConfiguration config) {{
        services.AddCors(options => {{
            options.AddPolicy("AllowAll", builder =>
                builder.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());
        }});

        var jwtKey = config["JWT_SECRET"] ?? "super_secret_jwt_key_12345_67890_fallback";
        services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
            .AddJwtBearer(options => {{
                options.TokenValidationParameters = new TokenValidationParameters {{
                    ValidateIssuerSigningKey = true,
                    IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwtKey)),
                    ValidateIssuer = false,
                    ValidateAudience = false
                }};
            }});

        return services;
    }}
}}
"""

        # 2. Controllers & DTOs
        for contract in contracts:
            entity = contract.entity_name

            # DTOs
            files[f"src/Application/DTOs/{entity}Dtos.cs"] = f"""namespace {project_name}.Application.DTOs;

public record Create{entity}RequestDto(string Name);
public record {entity}ResponseDto(Guid Id, string Name);
public record LoginRequestDto(string Email, string Password);
public record AuthTokenResponseDto(string Token, DateTime ExpiresAt);
"""

            # Controller
            endpoints_code: List[str] = []
            for ep in contract.endpoints:
                if ep.http_method == "GET":
                    endpoints_code.append(f"""    [HttpGet("{ep.path.replace(contract.base_path, '').strip('/')}")]
    public IActionResult HandleGet() => Ok();""")
                elif ep.http_method == "POST":
                    endpoints_code.append(f"""    [HttpPost("{ep.path.replace(contract.base_path, '').strip('/')}")]
    public IActionResult HandlePost() => Ok();""")

            files[f"src/API/Controllers/{entity}sController.cs"] = f"""using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Authorization;
using {project_name}.Application.DTOs;

namespace {project_name}.API.Controllers;

[ApiController]
[Route("{contract.base_path.strip('/')}")]
public class {entity}sController : ControllerBase {{
{chr(10).join(endpoints_code)}
}}
"""

        return files
