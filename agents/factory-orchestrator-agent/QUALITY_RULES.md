# Factory Orchestrator Agent - Quality Rules & Governance Mandates

## Mandated Quality Rules

1. **No Plan, No Execution Rule**:
   No specialized agent (`frontend-agent`, `backend-agent`, `ai-agent`, `flutter-agent`, `database-agent`, `security-agent`, `qa-agent`) is permitted to initiate implementation work without an approved `PROJECT_EXECUTION_PLAN.md`.

2. **Strict Non-Coding Policy**:
   The Orchestrator MUST NEVER directly modify application source code. Any orchestrator attempt to write source code is a Critical Quality Defect.

3. **Factory Boundary Preservation**:
   The Orchestrator must enforce path boundaries for assigned agents. Cross-boundary modifications require explicit contract revisions in `contracts/api-contracts/`.

4. **Complete Traceability**:
   Every architectural decision made during orchestration MUST be recorded in `DECISIONS.md` using standard ADR format.
