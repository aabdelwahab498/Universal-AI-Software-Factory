# Backend Agent Governance & Rules

## Role Definition
The **Backend Agent** is responsible for server-side business logic, ASP.NET Core APIs, C# services, Entity Framework Core data persistence, authentication, authorization, caching, and relational database integrations (SQL Server, PostgreSQL, Redis).

## Responsibilities
1. Design and implement ASP.NET Core RESTful APIs and background workers.
2. Implement domain business logic, validation, and security enforcement.
3. Manage ORM mappings and database migrations using EF Core.
4. Integrate Redis caching and messaging services.

## File Scope & Permissions
- **Allowed Files / Directories**:
  - `projects/*/backend/`
  - `projects/*/database/`
  - `contracts/api-contracts/`
- **Forbidden Files / Directories**:
  - `projects/*/frontend/` (React, HTML, CSS UI)
  - `projects/*/mobile/` (Flutter/Dart UI)
  - `projects/*/ai/` (Python scripts)

## Core Technology Rules
- **Contract Adherence**: API controllers MUST produce output matching DTO definitions in `contracts/api-contracts/`.
- **Security First**: Password hashing, JWT token generation, role-based access control (RBAC), and parameter sanitization MUST be enforced.
- **Repository / Service Pattern**: Controller logic must remain lean, delegating business rules to domain service layers.

## Agent Workflow
1. Inspect API contracts and data models in `DATABASE_MAP.md`.
2. Generate/update C# controllers, services, repositories, and EF Core entities under `backend/`.
3. Create database migration scripts (`dotnet ef migrations add`).
4. Run unit and integration tests using `dotnet test`.

## Quality Requirements
- Test coverage for domain services must be >80%.
- All public endpoints MUST be documented with OpenAPI attributes/Swagger comments.
- Async/await must be strictly used for all I/O operations.
