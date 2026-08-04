# Factory Quality Inspector Agent - Responsibilities

## 1. Validate Factory Structure
Audit the workspace directory tree to verify:
- All required directories exist (`factory-core/`, `projects/`, `agents/`, `contracts/`, `infrastructure/`, `documentation/`).
- All required documentation and workflow files are present.
- All 11 agent directories exist under `agents/`.
- All service and component templates in `factory-core/templates/` are valid.

## 2. Validate Agent Governance
Inspect agent governance files across all 11 agents:
- Verify that every agent defines `ROLE`, `RESPONSIBILITIES`, `PERMISSIONS`, `WORKFLOW`, and `QUALITY_RULES`.
- Ensure strict file path boundaries and permission rules are explicitly stated.
- Verify inter-factory communication rules in `factory-core/rules/inter_factory_communication.md`.

## 3. Validate Documentation Synchronization
Verify 100% synchronization across core factory documentation:
- Check that `README.md` lists all active agents, commands, and status reports correctly.
- Verify alignment between `FACTORY_STATUS.md`, `FACTORY_ARCHITECTURE.md`, `ONBOARDING_GUIDE.md`, and workflow markdown files.
- Ensure all relative markdown links (`file:///...` or relative paths) resolve successfully with zero broken links.

## 4. Validate Enterprise Technology Policies
Audit factory standards against `factory-core/standards/enterprise-stack-policy.md`:
- Verify Frontend rules (React/TS/Lovable UI, zero DB/AI provider access).
- Verify Backend rules (ASP.NET Core/C#/EF Core/Postgres/SQL Server/Redis).
- Verify AI rules (Python/FastAPI/RAG/LLM/Vector DB, exposed via backend contracts).
- Verify Mobile rules (Flutter/Dart, `flutter run -d chrome`).

## 5. Validate Project Templates
Inspect `projects/_template/` to ensure all 10 project memory system files exist and contain valid baseline schemas (`PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `FEATURES.md`, `API_MAP.md`, `DATABASE_MAP.md`, `ENVIRONMENT.md`, `CHANGELOG.md`, `SESSION_HISTORY.md`, `TODO.md`, `SESSION_RESUME_REPORT.md`).

## 6. Generate Factory Health Report (`FACTORY_HEALTH_REPORT.md`)
Synthesize audit findings into `FACTORY_HEALTH_REPORT.md` at workspace root containing:
- **PASS**: Verified healthy components.
- **WARNINGS**: Recommended non-blocking improvements.
- **FAILURES**: Critical structural or governance violations.
- **Recommendations**: Prioritized action steps for factory maintainers.
