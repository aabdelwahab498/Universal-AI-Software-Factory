# Universal Factory Governance Rules

## Core Governance Tenets

1. **Isolation & Autonomy**:
   Each factory agent operates autonomously within its designated file boundaries. An agent MUST NOT edit files in forbidden directories.

2. **Quality Gate Compliance**:
   No code is merged into `staging` or `main` without passing QA Agent Quality Gates (unit tests, contract verification, security scan).

3. **Continuous Knowledge System Update**:
   All architectural modifications must update the project's memory system in `projects/<project-name>/`.

4. **Zero Production Secret Leakage**:
   Configuration parameters and credentials MUST be managed exclusively via environment variables specified in `ENVIRONMENT.md`.
