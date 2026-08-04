# Command: Continue Session

## Purpose
Restore previous project memory, load current technical state, and resume engineering work seamlessly from past sessions.

## Required Agents
- `factory-orchestrator-agent` (Context Recovery)
- `architect-agent` (Review)

## Input
- Target `Project Name` (`projects/<project-name>/`).

## Workflow Steps
1. Execute `factory-core/memory-engine/context_loader.md` to parse `PROJECT_CONTEXT.md` and `ARCHITECTURE.md`.
2. Read historical log from `SESSION_HISTORY.md` to identify last modified files and completed tasks.
3. Inspect `DECISIONS.md` for active ADRs and architectural constraints.
4. Read pending backlog items from `TODO.md`.
5. Generate `SESSION_RESUME_REPORT.md` inside `projects/<project-name>/`.
6. Present current state summary and recommended next action to developer.

## Output
- Active context loaded.
- `SESSION_RESUME_REPORT.md` generated with prioritized next steps.

## Quality Checks
- Zero context loss across agent session restarts.
