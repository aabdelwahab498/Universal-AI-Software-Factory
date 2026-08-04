# Session Memory Engine - Session Manager Spec

## Purpose
The **Session Manager** maintains a continuous audit trail of all developer and AI agent interactions, tracking active work turns, files modified, technical decisions reached, and next steps in `SESSION_HISTORY.md`.

## Active Turn Protocol

### 1. Session Start
- Timestamp turn start time.
- Load active context using `context_loader.md`.
- Register acting agent (e.g., `frontend-agent`, `backend-agent`, `factory-orchestrator-agent`).

### 2. Turn Logging
- Log modified files:
  ```markdown
  - **Files Modified**:
    - `backend/Controllers/AuthController.cs`
    - `contracts/api-contracts/v1/openapi.yaml`
  ```

### 3. Session End & Persistence
- Write session summary block to `SESSION_HISTORY.md`:
  ```markdown
  ## Session: YYYY-MM-DD (Session #XXX)
  - **Agent**: [Agent Name]
  - **Focus**: [Task Summary]
  - **Summary**: [Accomplishments]
  - **Files Modified**: [File Links]
  - **Next Recommended Steps**: [Backlog Items]
  ```
- If version tags or features were completed, update `CHANGELOG.md` and `TODO.md`.
