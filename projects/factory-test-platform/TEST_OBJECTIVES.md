# Factory Test Platform - Test Objectives

This document specifies the 8 core factory validation scenarios tested by the simulation environment.

---

## 1. Project Onboarding Test
- **Objective**: Verify that `factory-core/workflows/import_project.md` successfully receives the test repository and initializes memory tracking files.
- **Pass Criteria**: All 10 memory files cloned and populated without error.

---

## 2. Analyzer Agent Test
- **Objective**: Verify that `project-analyzer-agent` scans manifests across all 4 sub-factories (Frontend, Backend, AI, Mobile) without modifying source code.
- **Pass Criteria**: Output `PROJECT_ANALYSIS.md`, `TECH_STACK.md`, `ARCHITECTURE_MAP.md`, `RISK_REPORT.md`, and `MIGRATION_PLAN.md`. Zero source file edits.

---

## 3. Orchestrator Agent Test
- **Objective**: Verify that `factory-orchestrator-agent` ingests intelligence reports and generates `PROJECT_EXECUTION_PLAN.md`.
- **Pass Criteria**: Valid execution plan generated with target architecture and implementation phases.

---

## 4. Agent Assignment Test
- **Objective**: Verify automated stack-based agent assignment:
  - `frontend/` (React/TS) -> `frontend-agent`
  - `backend/` (ASP.NET Core/C#) -> `backend-agent`
  - `ai/` (Python/FastAPI) -> `ai-agent`
  - `mobile/` (Flutter/Dart) -> `flutter-agent`
  - `database/` (Postgres) -> `database-agent`
- **Pass Criteria**: 100% accurate assignment matching Enterprise Stack Policy rules.

---

## 5. API Contract Generation Test
- **Objective**: Verify OpenAPI 3.0+ contract spec creation in `contracts/api-contracts/v1/`.
- **Pass Criteria**: Valid OpenAPI contract matching DTOs across Backend, AI, Frontend, and Mobile.

---

## 6. Database Mapping Test
- **Objective**: Verify database entity mapping and migration specification in `DATABASE_MAP.md`.
- **Pass Criteria**: Entity schemas mapped cleanly to PostgreSQL demo table definitions.

---

## 7. Flutter Web Preview Test
- **Objective**: Verify Flutter mobile application rapid preview workflow using:
  ```bash
  flutter run -d chrome
  ```
- **Pass Criteria**: Mobile widget structure compiles cleanly in Chrome browser preview mode.

---

## 8. Docker Deployment Simulation Test
- **Objective**: Verify multi-container orchestration using `infrastructure/docker-compose.yml` and Nginx reverse proxy gateway routing.
- **Pass Criteria**: Nginx gateway proxy routes `/api/v1/` to ASP.NET Core backend and `/api/v1/ai/` to FastAPI AI service cleanly.
