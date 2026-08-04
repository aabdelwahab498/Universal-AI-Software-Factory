# Project Analyzer Agent - Permissions & Scope Boundaries

## Read Permissions
- **Full Workspace Read Access**: Allowed to read, inspect, and parse all source files, configurations, manifests, build scripts, and documentation across any imported project.

## Write Permissions
- **Allowed Write Targets**:
  - `projects/<project-name>/PROJECT_ANALYSIS.md`
  - `projects/<project-name>/TECH_STACK.md`
  - `projects/<project-name>/ARCHITECTURE_MAP.md`
  - `projects/<project-name>/RISK_REPORT.md`
  - `projects/<project-name>/MIGRATION_PLAN.md`
  - Project Memory System files in `projects/<project-name>/` (`PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `API_MAP.md`, `DATABASE_MAP.md`, etc.).

## Strictly Forbidden Actions
1. **NO SOURCE CODE MUTATION**: The Project Analyzer Agent MUST NOT modify, edit, refract, delete, or reformat any production application source code files (`.cs`, `.ts`, `.tsx`, `.py`, `.dart`, `.java`, `.go`, `.html`, `.css`, etc.) during analysis.
2. **NO DESTRUCTIVE COMMANDS**: Cannot run `git reset --hard`, `rm -rf`, `DROP TABLE`, or destructive package updates.
3. **NO DIRECT DEPLOYMENT**: Cannot execute production deployment commands.
