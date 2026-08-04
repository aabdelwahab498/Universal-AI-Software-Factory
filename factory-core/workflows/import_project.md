# Workflow: Import Project & Onboarding Intelligence

This workflow defines the standardized procedure for receiving and analyzing external or newly initialized software projects without modifying source code before approval.

```
+------------------+
| Receive Project  |
+--------+---------+
         |
         v
+------------------+
|   Scan Codebase  |  <-- Project Analyzer Agent
+--------+---------+
         |
         v
+------------------+
| Deep Analysis    |  <-- Detect Stack, DB, APIs, Auth, Risk
+--------+---------+
         |
         v
+------------------+
| Generate Docs    |  <-- 5 Intelligence Files + Project Memory System
+--------+---------+
         |
         v
+------------------+
| Create Memory    |  <-- Clone projects/_template/
+--------+---------+
         |
         v
+------------------+
| Assign Agents    |  <-- Frontend, Backend, AI, Mobile, Security, QA
+--------+---------+
         |
         v
+------------------+
| Wait for Approval|  <-- Lead Architect / Human Review
+------------------+
```

## Detailed Execution Steps

### Step 1: Receive Project
- Place imported project repository or code under `projects/<project-name>/` or register repository URI.

### Step 2: Scan Codebase
- Project Analyzer Agent scans root and nested directory manifests (`package.json`, `.csproj`, `requirements.txt`, `pubspec.yaml`, `Dockerfile`, etc.).

### Step 3: Deep Analysis
- Analyze folder structure, dependency graph, framework versions, database contexts, API contracts, auth strategy, and containerization setup.

### Step 4: Generate Documentation
- Generate 5 project intelligence files inside `projects/<project-name>/`:
  1. `PROJECT_ANALYSIS.md`
  2. `TECH_STACK.md`
  3. `ARCHITECTURE_MAP.md`
  4. `RISK_REPORT.md`
  5. `MIGRATION_PLAN.md`

### Step 5: Create Project Memory
- Populate Project Memory System files (`PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `FEATURES.md`, `API_MAP.md`, `DATABASE_MAP.md`, `ENVIRONMENT.md`, `CHANGELOG.md`, `SESSION_HISTORY.md`, `TODO.md`).

### Step 6: Assign Required Agents
- Emit factory agent assignments:
  - React / TS / Angular / Vue / Lovable UI -> `frontend-agent`
  - ASP.NET Core / C# / EF Core / Postgres / SQL Server -> `backend-agent`
  - Python / FastAPI / LLM / RAG / Vector DB -> `ai-agent`
  - Flutter / Dart Mobile -> `flutter-agent` (`flutter run -d chrome`)
  - DB Schemas / Migrations -> `database-agent`
  - Auth / Secrets / OWASP -> `security-agent`
  - Testing / Quality Gates -> `qa-agent`

### Step 7: Wait for Approval
- Present `PROJECT_ANALYSIS.md`, `RISK_REPORT.md`, and `MIGRATION_PLAN.md` to Lead Architect or User.
- **Rule Enforcement**: Zero source code changes occur until explicit approval is granted.
