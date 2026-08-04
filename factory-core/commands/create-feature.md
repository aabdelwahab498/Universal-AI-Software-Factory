# Command: Create Feature

## Purpose
Safely develop, test, and integrate a new product feature across production factories without breaking API contracts or architectural boundaries.

## Required Agents
- `factory-orchestrator-agent` (Orchestration & Planning)
- `architect-agent` (Contract Definition)
- Assigned Specialized Agents (`frontend-agent`, `backend-agent`, `ai-agent`, `flutter-agent`, `database-agent`, `qa-agent`)

## Input
- Feature Specification & Requirements in `FEATURES.md`.

## Workflow Steps
1. **Contract Definition**: Architect Agent updates or creates OpenAPI contracts in `contracts/api-contracts/`.
2. **Execution Planning**: Factory Orchestrator generates `PROJECT_EXECUTION_PLAN.md`.
3. **Approval Checkpoint**: User/Lead Architect approves `PROJECT_EXECUTION_PLAN.md`.
4. **Specialized Implementation**:
   - `database-agent` generates DB migrations (`backend/` or `database/`).
   - `backend-agent` implements ASP.NET Core controllers and domain services.
   - `ai-agent` implements Python FastAPI microservices or RAG pipelines.
   - `frontend-agent` or `flutter-agent` implements UI interfaces (`flutter run -d chrome`).
5. **Quality Gate Validation**: `qa-agent` runs automated linting, unit tests, and integration checks.
6. **Documentation Sync**: Update `CHANGELOG.md`, `API_MAP.md`, and `SESSION_HISTORY.md`.

## Output
- Tested feature implementation.
- Updated documentation and changelog.

## Quality Checks
- Test coverage >80%.
- Zero OpenAPI contract schema mismatches.
