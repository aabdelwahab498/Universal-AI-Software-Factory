# Workflow: Project Onboarding

When a new external project is imported or initialized in the Universal AI Software Factory:

## Phase 1: Structure Analysis
1. Inspect file tree and identify root project directories.
2. Determine existing components (Frontend, Backend, AI, Mobile, DB, Infrastructure).

## Phase 2: Technology Detection
1. Scan dependency files:
   - Frontend: `package.json` (React, Vue, TS, Next.js).
   - Backend: `.csproj` / `Program.cs` (ASP.NET Core, C#), `pom.xml`, `go.mod`.
   - AI: `requirements.txt` / `pyproject.toml` (FastAPI, PyTorch, LangChain).
   - Mobile: `pubspec.yaml` (Flutter, Dart).
2. Document detected stack and dependencies.

## Phase 3: Project Memory Initialization
1. Copy template files from `projects/_template/` into `projects/<new-project-name>/`.
2. Populate `PROJECT_CONTEXT.md` with identity, domain, and stakeholder info.
3. Generate initial `ARCHITECTURE.md` mapping detected components.
4. Record baseline endpoints in `API_MAP.md` and database schemas in `DATABASE_MAP.md`.

## Phase 4: Risk & Gap Analysis
1. Identify missing security controls, uncontracted endpoints, or missing tests.
2. Formulate prioritized backlog items in `TODO.md`.

## Phase 5: Execution Planning
1. Architect Agent reviews project memory and produces initial roadmap.
2. DO NOT modify feature code until onboarding analysis phase is complete.
