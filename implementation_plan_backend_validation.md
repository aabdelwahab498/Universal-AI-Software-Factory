# Real Backend Factory Validation Sprint (v0.90)

**Goal**: Validate that the frozen Universal AI Software Factory can autonomously generate, build, test, and evaluate real production‑grade backend applications in three supported stacks (ASP.NET Core, FastAPI, NestJS) covering three benchmark scenarios (CRUD, SaaS, Enterprise).

---

## User Review Required

> [!IMPORTANT]
> This plan outlines a multi‑stage validation that will *create* new source files under the workspace (generated projects) and execute external build tools (`dotnet`, `npm`, `python`). No changes will be made to the core factory runtime.
>
> Please confirm that you are comfortable with:
>
> 1. Allowing the agents to write code under `benchmark_projects/`.
> 2. Running the external commands listed (they may download dependencies from the internet).
> 3. Storing the generated quality metrics in `validation_reports/`.
>
> If you would like any constraints (e.g., restrict to a specific database) let us know before we start.

---

## Open Questions

1. **Database choice** – Should the generated backends target PostgreSQL, SQLite, or a generic DB? (FastAPI can use SQLite for simplicity; ASP.NET and NestJS often use PostgreSQL.)
2. **Authentication scheme** – JWT‑based token auth is preferred for all stacks, but ASP.NET also supports Identity. Which do you prefer?
3. **Docker base images** – Any restrictions on OS or base images (e.g., `python:3.11-slim`, `mcr.microsoft.com/dotnet/aspnet:8.0`)?
4. **Quality thresholds** – Do you have minimum acceptable values for coverage, lint score, or static‑analysis findings?
5. **Resource limits** – Should the validation run be limited to a maximum wall‑clock time (e.g., 30 min per project) or cost ceiling?

---

## Proposed Changes (No core code modifications)

### [NEW] `benchmark_projects/`
- Sub‑folders for each generated project:
  - `fastapi/crud_backend/`
  - `aspnet/crud_backend/`
  - `nestjs/crud_backend/`
  - `fastapi/saas_backend/`
  - `aspnet/saas_backend/`
  - `nestjs/saas_backend/`
  - `fastapi/enterprise_backend/`
  - `aspnet/enterprise_backend/`
  - `nestjs/enterprise_backend/`

### [NEW] `validation_reports/`
- JSON/Markdown files summarising per‑project quality metrics, failure logs, LLM cost, and execution timestamps.

### [NEW] CI/Build scripts (generated inside each project)
- FastAPI: `pytest`, `coverage`, `bandit`, `Dockerfile`, optional GitHub Actions workflow.
- ASP.NET: `dotnet build`, `dotnet test`, Dockerfile.
- NestJS: `npm ci`, `npm run lint`, `npm test`, Dockerfile.

No modifications to existing factory modules are required; we will invoke the existing **CodeGenerationPipeline** (`factory-runtime/pipeline/code_pipeline.py`) with appropriate prompts.

---

## Verification Plan

1. **Generation** – Run the pipeline for each stack/benchmark using the prompt templates defined in this plan. Capture the generated code directory.
2. **Build & Test** – Execute the appropriate build commands, capture stdout/stderr, and record success/failure.
3. **Static Analysis** – Run linters (`flake8`/`bandit` for Python, `dotnet format`/`sonar-scanner` for C#, `eslint` for NestJS) and record any findings.
4. **Coverage** – Use `coverage xml` (Python), `coverlet` (C#), `nyc` (Node) to obtain % coverage.
5. **Documentation** – Verify presence of OpenAPI/Swagger JSON, README, and Dockerfile.
6. **Deployment Readiness** – Build Docker images (`docker build .`) and ensure they complete without errors.
7. **Metrics Aggregation** – Store all metrics in `validation_reports/<project>.json` and create a consolidated `final_report.md`.

---

## Success Criteria

- **Generation success** for all 9 projects (no fatal syntax errors).
- **Build success** for each stack.
- **Test suite** runs with ≥ 80 % overall coverage.
- **Security scan** reports no high‑severity findings.
- **Docker image** builds without errors.
- **Overall success rate** ≥ 80 % (7/9 projects) to deem the Factory ready for v1.0.

---

*Prepared by the Chief Software Validation Architect – v0.90 Validation Sprint*
