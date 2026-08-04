# Factory Test Platform - Project Context

## Purpose
The **Factory Test Platform** (`projects/factory-test-platform/`) serves as a controlled validation laboratory for the Universal AI Software Factory Workspace. Its sole function is to simulate the end-to-end engineering lifecycle for testing project onboarding, analyzer scanning, orchestrator execution planning, agent assignments, API contract generation, database mapping, Flutter web preview, and Docker container deployment.

## Non-Negotiable Rules
1. **Validation Laboratory Only**: Do NOT build production features. The platform exists exclusively to validate factory workflows.
2. **Controlled Scope**: All components (Frontend, Backend, AI, Mobile, DB, Infrastructure) are minimal demo stubs.
3. **Isolation**: Changes in `factory-test-platform/` must not affect other projects or core agent governance definitions.

## Stakeholders
- **Auditor**: Factory Quality Inspector Agent
- **Orchestrator**: Factory Orchestrator Agent
- **Inspector**: Project Analyzer Agent
