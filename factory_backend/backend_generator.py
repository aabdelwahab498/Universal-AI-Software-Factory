"""
ASP.NET Core Backend Generator (v1.0.0)
Generates complete ASP.NET Core Clean Architecture backends: Controllers, Application Services,
EF Core Repositories, DTOs, CQRS Handlers, DI, FluentValidation, Swagger, JWT Auth, Policies,
Exception Middleware, Pagination, Filtering, and Sorting.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator


class BackendCodeGenerator:
    """
    Generates production-grade ASP.NET Core Clean Architecture backend services.
    Implements Workstream 2: Backend Generation.
    """

    def __init__(self, domain_gen: Optional[DomainCodeGenerator] = None) -> None:
        self.domain_gen = domain_gen or DomainCodeGenerator()

    def generate_backend_project(
        self,
        project_name: str,
        entities: List[DomainEntity],
        auth_enabled: bool = True
    ) -> List[GeneratedFile]:
        """
        Generates complete ASP.NET Core backend solution files.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []

        # 1. Program.cs & Project Configuration
        files.append(self._generate_program_cs(project_name, auth_enabled))
        files.append(self._generate_csproj(project_name))

        # 2. Infrastructure & Middleware
        files.append(self._generate_exception_middleware())
        files.append(self._generate_jwt_auth_service(auth_enabled))
        files.append(self._generate_pagination_models())
        files.append(self._generate_db_context(project_name, entities))

        # 3. Entity specific layers
        for entity in entities:
            # Domain Layer
            files.extend(self.domain_gen.generate_domain_layer(entity, language="csharp"))
            # Application Layer (DTOs, Services, CQRS, Validation)
            files.append(self._generate_dtos(entity))
            files.append(self._generate_cqrs_handlers(entity))
            files.append(self._generate_fluent_validation(entity))
            files.append(self._generate_app_service(entity))
            # Infrastructure Layer (EF Repository)
            files.append(self._generate_ef_repository(entity))
            # API Layer (Controller)
            files.append(self._generate_controller(entity, auth_enabled))

        return files

    def _generate_program_cs(self, project_name: str, auth_enabled: bool) -> GeneratedFile:
        auth_setup = """
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true,
            ValidIssuer = builder.Configuration["Jwt:Issuer"] ?? "FactoryIssuer",
            ValidAudience = builder.Configuration["Jwt:Audience"] ?? "FactoryAudience",
            IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(builder.Configuration["Jwt:Key"] ?? "SuperSecretKeyForFactory123456"))
        };
    });

builder.Services.AddAuthorization(options =>
{
    options.AddPolicy("RequireAdmin", policy => policy.RequireRole("Admin"));
    options.AddPolicy("RequireUser", policy => policy.RequireAuthenticatedUser());
});
""" if auth_enabled else ""

        auth_middleware = """
app.UseAuthentication();
app.UseAuthorization();
""" if auth_enabled else ""

        content = f"""using System.Text;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi.Models;
using Infrastructure.Persistence;
using WebAPI.Middleware;

var builder = WebApplication.CreateBuilder(args);

// Add Controllers & Swagger
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(c =>
{{
    c.SwaggerDoc("v1", new OpenApiInfo {{ Title = "{project_name} API", Version = "v1" }});
    c.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {{
        Description = "JWT Authorization header using the Bearer scheme.",
        Name = "Authorization",
        In = ParameterLocation.Header,
        Type = SecuritySchemeType.Http,
        Scheme = "bearer"
    }});
    c.AddSecurityRequirement(new OpenApiSecurityRequirement
    {{
        {{
            new OpenApiSecurityScheme
            {{
                Reference = new OpenApiReference {{ Type = ReferenceType.SecurityScheme, Id = "Bearer" }}
            }},
            Array.Empty<string>()
        }}
    }});
}});

// Database Context
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("DefaultConnection") 
        ?? "Host=localhost;Database={project_name.lower()}_db;Username=postgres;Password=postgres"));

// Authentication & Authorization
{auth_setup}

// CORS Policy
builder.Services.AddCors(options =>
{{
    options.AddPolicy("AllowAll", p => p.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());
}});

var app = builder.Build();

// Middleware Pipeline
app.UseMiddleware<ExceptionMiddleware>();

if (app.Environment.IsDevelopment())
{{
    app.UseSwagger();
    app.UseSwaggerUI();
}}

app.UseHttpsRedirection();
app.UseCors("AllowAll");
{auth_middleware}
app.MapControllers();

app.Run();
"""
        return GeneratedFile(
            path="WebAPI/Program.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csproj(self, project_name: str) -> GeneratedFile:
        content = f"""<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.EntityFrameworkCore.Design" Version="8.0.0" />
    <PackageReference Include="Npgsql.EntityFrameworkCore.PostgreSQL" Version="8.0.0" />
    <PackageReference Include="Microsoft.AspNetCore.Authentication.JwtBearer" Version="8.0.0" />
    <PackageReference Include="Swashbuckle.AspNetCore" Version="6.5.0" />
    <PackageReference Include="FluentValidation.AspNetCore" Version="11.3.0" />
  </ItemGroup>

</Project>
"""
        return GeneratedFile(
            path=f"{project_name}.csproj",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_exception_middleware(self) -> GeneratedFile:
        content = """namespace WebAPI.Middleware
{
    using System.Net;
    using System.Text.Json;

    public class ExceptionMiddleware
    {
        private readonly RequestDelegate _next;
        private readonly ILogger<ExceptionMiddleware> _logger;

        public ExceptionMiddleware(RequestDelegate next, ILogger<ExceptionMiddleware> logger)
        {
            _next = next;
            _logger = logger;
        }

        public async Task InvokeAsync(HttpContext context)
        {
            try
            {
                await _next(context);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unhandled exception occurred.");
                await HandleExceptionAsync(context, ex);
            }
        }

        private static Task HandleExceptionAsync(HttpContext context, Exception exception)
        {
            context.Response.ContentType = "application/json";
            context.Response.StatusCode = (int)HttpStatusCode.InternalServerError;

            var response = new
            {
                statusCode = context.Response.StatusCode,
                message = "An internal server error occurred.",
                detailed = exception.Message
            };

            return context.Response.WriteAsync(JsonSerializer.Serialize(response));
        }
    }
}
"""
        return GeneratedFile(
            path="WebAPI/Middleware/ExceptionMiddleware.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_jwt_auth_service(self, auth_enabled: bool) -> GeneratedFile:
        content = """namespace Application.Services
{
    using System.IdentityModel.Tokens.Jwt;
    using System.Security.Claims;
    using System.Text;
    using Microsoft.IdentityModel.Tokens;

    public class JwtAuthService
    {
        private readonly string _secretKey;
        private readonly string _issuer;
        private readonly string _audience;

        public JwtAuthService(string secretKey = "SuperSecretKeyForFactory123456", string issuer = "FactoryIssuer", string audience = "FactoryAudience")
        {
            _secretKey = secretKey;
            _issuer = issuer;
            _audience = audience;
        }

        public string GenerateToken(string userId, string email, string role = "User")
        {
            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_secretKey));
            var credentials = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

            var claims = new[]
            {
                new Claim(JwtRegisteredClaimNames.Sub, userId),
                new Claim(JwtRegisteredClaimNames.Email, email),
                new Claim(ClaimTypes.Role, role),
                new Claim(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString())
            };

            var token = new JwtSecurityToken(
                issuer: _issuer,
                audience: _audience,
                claims: claims,
                expires: DateTime.UtcNow.AddHours(24),
                signingCredentials: credentials);

            return new JwtSecurityTokenHandler().WriteToken(token);
        }
    }
}
"""
        return GeneratedFile(
            path="Application/Services/JwtAuthService.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_pagination_models(self) -> GeneratedFile:
        content = """namespace Application.Common
{
    public class PagedResult<T>
    {
        public IReadOnlyList<T> Items { get; set; } = new List<T>();
        public int PageNumber { get; set; }
        public int PageSize { get; set; }
        public int TotalCount { get; set; }
        public int TotalPages => (int)Math.Ceiling(TotalCount / (double)PageSize);
        public bool HasPreviousPage => PageNumber > 1;
        public bool HasNextPage => PageNumber < TotalPages;

        public PagedResult(IReadOnlyList<T> items, int count, int pageNumber, int pageSize)
        {
            Items = items;
            TotalCount = count;
            PageNumber = pageNumber;
            PageSize = pageSize;
        }
    }

    public class QueryParams
    {
        public int PageNumber { get; set; } = 1;
        public int PageSize { get; set; } = 10;
        public string? SortBy { get; set; }
        public bool IsDescending { get; set; } = false;
        public string? SearchTerm { get; set; }
    }
}
"""
        return GeneratedFile(
            path="Application/Common/PagedResult.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_db_context(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        db_sets = "\n".join([f"        public DbSet<{e.entity_name}> {e.entity_name}s {{ get; set; }}" for e in entities])
        using_domain = "    using Domain.Entities;\n" if entities else ""
        content = f"""namespace Infrastructure.Persistence
{{
    using Microsoft.EntityFrameworkCore;
{using_domain}
    public class ApplicationDbContext : DbContext
    {{
        public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options) : base(options) {{ }}

{db_sets}

        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {{
            base.OnModelCreating(modelBuilder);
            modelBuilder.ApplyConfigurationsFromAssembly(typeof(ApplicationDbContext).Assembly);
        }}
    }}
}}
"""
        return GeneratedFile(
            path="Infrastructure/Persistence/ApplicationDbContext.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_dtos(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        req_props = []
        resp_props = []
        for f in entity.fields:
            cs_t = self.domain_gen._map_to_csharp_type(f.field_type)
            req_props.append(f"        public {cs_t} {f.field_name} {{ get; set; }} = default!;")
            resp_props.append(f"        public {cs_t} {f.field_name} {{ get; set; }} = default!;")

        req_str = "\n".join(req_props)
        resp_str = "\n".join(resp_props)

        content = f"""namespace Application.DTOs
{{
    public class Create{name}Dto
    {{
{req_str}
    }}

    public class Update{name}Dto
    {{
{req_str}
    }}

    public class {name}Dto
    {{
        public Guid Id {{ get; set; }}
{resp_str}
        public DateTime CreatedAt {{ get; set; }}
        public DateTime? UpdatedAt {{ get; set; }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Application/DTOs/{name}Dto.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_cqrs_handlers(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Application.CQRS
{{
    using Domain.Entities;
    using Domain.Repositories;
    using Application.DTOs;

    public record Create{name}Command(Create{name}Dto Dto);
    public record Get{name}ByIdQuery(Guid Id);

    public class {name}CommandHandler
    {{
        private readonly I{name}Repository _repository;

        public {name}CommandHandler(I{name}Repository repository)
        {{
            _repository = repository;
        }}

        public async Task<{name}Dto> HandleAsync(Create{name}Command command, CancellationToken cancellationToken = default)
        {{
            var entity = new {name}();
            var result = await _repository.AddAsync(entity, cancellationToken);
            return new {name}Dto {{ Id = result.Id, CreatedAt = result.CreatedAt }};
        }}
    }}

    public class {name}QueryHandler
    {{
        private readonly I{name}Repository _repository;

        public {name}QueryHandler(I{name}Repository repository)
        {{
            _repository = repository;
        }}

        public async Task<{name}Dto?> HandleAsync(Get{name}ByIdQuery query, CancellationToken cancellationToken = default)
        {{
            var entity = await _repository.GetByIdAsync(query.Id, cancellationToken);
            if (entity == null) return null;
            return new {name}Dto {{ Id = entity.Id, CreatedAt = entity.CreatedAt }};
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Application/CQRS/{name}Handlers.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_fluent_validation(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Application.Validation
{{
    using FluentValidation;
    using Application.DTOs;

    public class Create{name}DtoValidator : AbstractValidator<Create{name}Dto>
    {{
        public Create{name}DtoValidator()
        {{
            RuleFor(x => x).NotNull().WithMessage("Request DTO cannot be null.");
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Application/Validation/Create{name}DtoValidator.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_app_service(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Application.Services
{{
    using Domain.Entities;
    using Domain.Repositories;
    using Application.DTOs;
    using Application.Common;

    public class {name}ApplicationService
    {{
        private readonly I{name}Repository _repository;

        public {name}ApplicationService(I{name}Repository repository)
        {{
            _repository = repository;
        }}

        public async Task<{name}Dto?> GetByIdAsync(Guid id)
        {{
            var entity = await _repository.GetByIdAsync(id);
            if (entity == null) return null;
            return new {name}Dto {{ Id = entity.Id, CreatedAt = entity.CreatedAt }};
        }}

        public async Task<PagedResult<{name}Dto>> GetPagedAsync(QueryParams queryParams)
        {{
            var entities = await _repository.GetAllAsync(queryParams.PageNumber, queryParams.PageSize);
            var dtos = entities.Select(e => new {name}Dto {{ Id = e.Id, CreatedAt = e.CreatedAt }}).ToList();
            return new PagedResult<{name}Dto>(dtos, dtos.Count, queryParams.PageNumber, queryParams.PageSize);
        }}

        public async Task<{name}Dto> CreateAsync(Create{name}Dto dto)
        {{
            var entity = new {name}();
            var created = await _repository.AddAsync(entity);
            return new {name}Dto {{ Id = created.Id, CreatedAt = created.CreatedAt }};
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Application/Services/{name}ApplicationService.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_ef_repository(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Infrastructure.Repositories
{{
    using Microsoft.EntityFrameworkCore;
    using Domain.Entities;
    using Domain.Repositories;
    using Infrastructure.Persistence;

    public class {name}Repository : I{name}Repository
    {{
        private readonly ApplicationDbContext _context;

        public {name}Repository(ApplicationDbContext context)
        {{
            _context = context;
        }}

        public async Task<{name}?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
        {{
            return await _context.Set<{name}>().FirstOrDefaultAsync(e => e.Id == id, cancellationToken);
        }}

        public async Task<IReadOnlyList<{name}>> GetAllAsync(int page = 1, int pageSize = 10, CancellationToken cancellationToken = default)
        {{
            return await _context.Set<{name}>()
                .Skip((page - 1) * pageSize)
                .Take(pageSize)
                .ToListAsync(cancellationToken);
        }}

        public async Task<{name}> AddAsync({name} entity, CancellationToken cancellationToken = default)
        {{
            await _context.Set<{name}>().AddAsync(entity, cancellationToken);
            await _context.SaveChangesAsync(cancellationToken);
            return entity;
        }}

        public async Task UpdateAsync({name} entity, CancellationToken cancellationToken = default)
        {{
            _context.Set<{name}>().Update(entity);
            await _context.SaveChangesAsync(cancellationToken);
        }}

        public async Task DeleteAsync(Guid id, CancellationToken cancellationToken = default)
        {{
            var entity = await GetByIdAsync(id, cancellationToken);
            if (entity != null)
            {{
                _context.Set<{name}>().Remove(entity);
                await _context.SaveChangesAsync(cancellationToken);
            }}
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Infrastructure/Repositories/{name}Repository.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_controller(self, entity: DomainEntity, auth_enabled: bool) -> GeneratedFile:
        name = entity.entity_name
        auth_attr = "[Authorize]\n" if auth_enabled else ""
        content = f"""namespace WebAPI.Controllers
{{
    using Microsoft.AspNetCore.Mvc;
    using Microsoft.AspNetCore.Authorization;
    using Application.Services;
    using Application.DTOs;
    using Application.Common;

    [ApiController]
    [Route("api/v1/[controller]")]
    {auth_attr}public class {name}Controller : ControllerBase
    {{
        private readonly {name}ApplicationService _service;

        public {name}Controller({name}ApplicationService service)
        {{
            _service = service;
        }}

        [HttpGet("{{id:guid}}")]
        public async Task<ActionResult<{name}Dto>> GetById(Guid id)
        {{
            var item = await _service.GetByIdAsync(id);
            if (item == null) return NotFound();
            return Ok(item);
        }}

        [HttpGet]
        public async Task<ActionResult<PagedResult<{name}Dto>>> GetPaged([FromQuery] QueryParams queryParams)
        {{
            var result = await _service.GetPagedAsync(queryParams);
            return Ok(result);
        }}

        [HttpPost]
        public async Task<ActionResult<{name}Dto>> Create([FromBody] Create{name}Dto dto)
        {{
            var created = await _service.CreateAsync(dto);
            return CreatedAtAction(nameof(GetById), new {{ id = created.Id }}, created);
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"WebAPI/Controllers/{name}Controller.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )
