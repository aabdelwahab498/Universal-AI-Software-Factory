# Universal AI Software Factory CLI (v0.1.0)

The **Factory CLI** is the primary executable command-line interface for the Universal AI Software Factory. It provides project onboarding, automated technology detection, contract-driven feature planning, security auditing, and release workflow management.

## Installation & Setup

Python 3.11+ is required.

```bash
# Optional: Install dependencies if PyYAML is desired
pip install -r factory-cli/requirements.txt
```

## Available CLI Commands

### 1. Check Factory Status
```bash
python factory-cli/factory.py status
```
Outputs factory version, active project counts, registered AI agents, and system health status.

### 2. Onboard a New Project
```bash
python factory-cli/factory.py onboard <project-name>
```
Creates a new project entry, clones `projects/_template` memory structure into `projects/<project-name>`, and registers the project in `projects/registry.json`.

### 3. Analyze Codebase Structure & Stack
```bash
python factory-cli/factory.py analyze <project-path>
```
Scans project directory, auto-detects technologies across Frontend, Backend, Database, AI Services, and Mobile, and generates `ANALYSIS_REPORT.md`.

### 4. Create Feature Execution Plan
```bash
python factory-cli/factory.py create-feature <feature-name> [--project <project-name>]
```
Generates a structured `PROJECT_EXECUTION_PLAN.md` based on `factory-core/workflows/feature_development.md`.

### 5. Run Security Audit Placeholder
```bash
python factory-cli/factory.py security [--project <project-name>]
```
Connects to `agents/security-agent` governance and generates a security audit report.

### 6. Prepare Release Workflow
```bash
python factory-cli/factory.py release [--project <project-name>]
```
Connects with `factory-core/workflows/release_process.md` and evaluates quality gates for release readiness.
