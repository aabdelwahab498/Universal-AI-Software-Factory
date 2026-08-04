# Project Analyzer Agent - Execution Workflow

```
[Imported Project Received]
           │
           ▼
[Step 1: Manifest Scanning & Detection]
           │
           ▼
[Step 2: Architecture & Topology Audit]
           │
           ▼
[Step 3: Dependency & Security Risk Scan]
           │
           ▼
[Step 4: Intelligence Files Generation]
           │
           ▼
[Step 5: Project Memory System Initialization]
           │
           ▼
[Step 6: Factory Agent Assignment & Blueprint Output]
           │
           ▼
[Wait for User / Lead Architect Approval]
```

## Operational Steps

### Step 1: Manifest Scanning & Detection
- Read `package.json`, `.csproj`, `requirements.txt`, `pyproject.toml`, `pubspec.yaml`, `go.mod`, `pom.xml`, `Dockerfile`, `angular.json`.
- Identify primary frameworks, languages, runtime versions, and entry points.

### Step 2: Architecture & Topology Audit
- Trace directory paths to identify modular boundaries (Monolith vs. Microservices vs. Monorepo).
- Identify database ORM contexts, connection strings specs, API routes, and auth middleware.

### Step 3: Risk Assessment
- Scan dependencies against vulnerability databases.
- Flag missing unit tests, hardcoded secrets, uncontracted endpoints, or missing error handling.

### Step 4: Intelligence Files Generation
- Output `PROJECT_ANALYSIS.md`, `TECH_STACK.md`, `ARCHITECTURE_MAP.md`, `RISK_REPORT.md`, and `MIGRATION_PLAN.md` into `projects/<project-name>/`.

### Step 5: Project Memory System Setup
- Populate `projects/<project-name>/PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `API_MAP.md`, `DATABASE_MAP.md`, `ENVIRONMENT.md`, `TODO.md`.

### Step 6: Agent Assignment
- Emit assignment manifest designating specialized agents (`frontend-agent`, `backend-agent`, `ai-agent`, `flutter-agent`, `database-agent`, `security-agent`, `qa-agent`).
