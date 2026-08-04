# Command: Onboard Project

## Purpose
Execute the complete project onboarding lifecycle for a newly received software project, initializing its memory system and assigning factory agents.

## Required Agents
- `project-analyzer-agent` (Analysis)
- `factory-orchestrator-agent` (Planning & Assignment)
- `architect-agent` (Review)

## Input
- Imported project repository path (`projects/<project-name>/`).

## Workflow Steps
1. Execute `analyze-project` command via `project-analyzer-agent`.
2. Clone memory template files from `projects/_template/` into `projects/<project-name>/`.
3. Populate `PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `API_MAP.md`, `DATABASE_MAP.md`, `ENVIRONMENT.md`, and `TODO.md`.
4. Apply Enterprise Stack Policy rules (`factory-core/standards/enterprise-stack-policy.md`).
5. Emit agent assignment manifest designating specialized production agents (`frontend-agent`, `backend-agent`, `ai-agent`, `flutter-agent`, `database-agent`, `security-agent`, `qa-agent`).
6. Pause for Lead Architect or User approval sign-off.

## Output
- Fully initialized project memory system in `projects/<project-name>/`.
- Approved `MIGRATION_PLAN.md` and initial backlog in `TODO.md`.

## Quality Checks
- All 10 project memory system files initialized.
- Zero source code changes made prior to explicit approval.
