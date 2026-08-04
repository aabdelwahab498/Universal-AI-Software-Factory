# Factory Orchestrator Agent - Permissions & Scope Boundaries

## Authorized Permissions (Can)
1. **Read Documentation Across Workspace**: Allowed to read all markdown documentation, intelligence reports, OpenAPI contracts, and config files across the workspace.
2. **Generate Planning Documents**: Allowed to create and update `PROJECT_EXECUTION_PLAN.md`, `DECISIONS.md`, and task assignment blueprints inside `projects/<project-name>/`.
3. **Assign & Coordinate Agents**: Authorized to delegate work packages to `frontend-agent`, `backend-agent`, `ai-agent`, `flutter-agent`, `database-agent`, `security-agent`, and `qa-agent`.
4. **Request Reviews & Gating Approval**: Authorized to pause execution flow and trigger review checkpoints.

## Strictly Forbidden Actions (Cannot)
1. **NO DIRECT CODE WRITING**: The Factory Orchestrator MUST NOT edit or write application source code (`.cs`, `.ts`, `.tsx`, `.py`, `.dart`, `.java`, `.go`, etc.).
2. **NO OVERRIDING FACTORY BOUNDARIES**: Cannot allow an agent to modify files outside its forbidden path rules (e.g., cannot allow `frontend-agent` to edit database migrations).
3. **NO UNAPPROVED MERGING**: Cannot bypass Quality Gates or deploy code without QA/Security clearance.
