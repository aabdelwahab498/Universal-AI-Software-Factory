# Factory Orchestrator Agent - Execution Workflow

```
[Project Analysis Complete]  <-- Input from project-analyzer-agent
           │
           ▼
[Step 1: Orchestrator Intelligence Review]
           │
           ▼
[Step 2: Create Execution Plan (PROJECT_EXECUTION_PLAN.md)]
           │
           ▼
[Step 3: Risk Assessment & Mitigation Setup]
           │
           ▼
[Step 4: Agent Assignment & Task Sequencing]
           │
           ▼
[Step 5: Approval Checkpoint]  <-- Wait for User / Lead Architect Approval
           │
           ▼
[Step 6: Controlled Implementation Execution]
```

## Detailed Stage Execution

### Stage 1: Orchestrator Intelligence Review
- Review `PROJECT_ANALYSIS.md`, `TECH_STACK.md`, `ARCHITECTURE_MAP.md`, `RISK_REPORT.md`, and `MIGRATION_PLAN.md`.

### Stage 2: Create Execution Plan
- Draft `PROJECT_EXECUTION_PLAN.md` defining target topology, implementation phases, and contract specs in `contracts/api-contracts/`.

### Stage 3: Risk Assessment & Mitigation Setup
- Map each risk from `RISK_REPORT.md` to specific agent tasks and mitigation checks.

### Stage 4: Agent Assignment & Task Sequencing
- Assign specialized agents based on tech stack rules and establish prerequisite order (e.g., API Contracts -> DB Schema -> Backend/AI API -> Frontend/Mobile UI).

### Stage 5: Approval Checkpoint
- Present `PROJECT_EXECUTION_PLAN.md` for human or Lead Architect approval.

### Stage 6: Controlled Implementation Execution
- Coordinate agent tasks sequentially. Audit agent PRs against Quality Gates before approving phase completion.
