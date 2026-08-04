# Command: Review Architecture

## Purpose
Perform an architectural review of an active project to ensure factory boundary isolation, contract adherence, and ADR alignment.

## Required Agents
- `architect-agent` (Lead)
- `database-agent` (Data Architecture)

## Input
- Project directory path (`projects/<project-name>/`).

## Workflow Steps
1. Audit `ARCHITECTURE.md` against current directory structure and codebase exports.
2. Verify inter-factory communication paths against `factory-core/rules/inter_factory_communication.md`.
3. Check for boundary violations (e.g., direct DB access in frontend/mobile or direct LLM calls in UI).
4. Verify database schema against `DATABASE_MAP.md`.
5. Update `DECISIONS.md` with any new Architectural Decision Records.

## Output
- Updated `ARCHITECTURE.md` and `DECISIONS.md`.
- Architectural review summary report.

## Quality Checks
- Zero illegal cross-boundary imports or dependencies.
