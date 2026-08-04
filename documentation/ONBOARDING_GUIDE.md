# Universal Factory Onboarding Guide

## How to Import, Analyze, Orchestrate, and Resume Software Projects

```
analyze-project ──> onboard-project ──> create-feature ──> continue-session ──> prepare-release ──> deploy-project
```

### Step 1: Run Project Analysis
Execute `analyze-project` command via `project-analyzer-agent` to generate 5 intelligence files without touching source code.

### Step 2: Run Project Onboarding
Execute `onboard-project` command to populate `projects/<project-name>/` memory system files.

### Step 3: Feature Development & Orchestration
Execute `create-feature` command to generate `PROJECT_EXECUTION_PLAN.md` and delegate implementation tasks to specialized agents.

### Step 4: Session Continuity & Resumption
Whenever a development session restarts:
- Execute `continue-session` command.
- The Session Continuity Engine runs `resume_workflow.md` to load project context and generate `SESSION_RESUME_REPORT.md`.

### Step 5: Security Audit, Release & Deployment
- Execute `security-audit` command for vulnerability scanning.
- Execute `prepare-release` command for version bumping and changelog finalization.
- Execute `deploy-project` command for zero-downtime container deployment.
