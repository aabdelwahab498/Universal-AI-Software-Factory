# Command: Analyze Project

## Purpose
Perform non-destructive intelligence scanning and deep structural analysis on an incoming software project repository before any code modifications occur.

## Required Agents
- `project-analyzer-agent` (Lead)
- `architect-agent` (Consultant)

## Input
- `Project Directory Path` (`projects/<project-name>/` or remote Git repository URL).

## Workflow Steps
1. **Manifest Scanning**: Scan root and nested configuration files (`package.json`, `.csproj`, `requirements.txt`, `pubspec.yaml`, `Dockerfile`, etc.).
2. **Stack & Version Detection**: Identify primary languages, frameworks, ORMs, DB engines, and runtime versions.
3. **Risk & Debt Audit**: Scan for missing security controls, hardcoded secrets, uncontracted endpoints, or missing unit tests.
4. **Intelligence File Generation**: Emit 5 intelligence files into `projects/<project-name>/`:
   - `PROJECT_ANALYSIS.md`
   - `TECH_STACK.md`
   - `ARCHITECTURE_MAP.md`
   - `RISK_REPORT.md`
   - `MIGRATION_PLAN.md`

## Output
- 5 standardized project intelligence files in `projects/<project-name>/`.

## Quality Checks
- Read-only source code restriction verified (zero source file edits).
- All 5 intelligence files exist and contain complete data.
