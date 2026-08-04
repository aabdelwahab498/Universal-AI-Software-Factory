# Factory Test Platform - Validation Plan

```
[Start Simulation Laboratory Audit]
                 │
                 ▼
[Step 1: Execute `onboard-project` Command]
                 │
                 ▼
[Step 2: Trigger `project-analyzer-agent` Scan]
                 │
                 ▼
[Step 3: Trigger `factory-orchestrator-agent` Planning]
                 │
                 ▼
[Step 4: Audit Specialized Agent Assignments]
                 │
                 ▼
[Step 5: Validate OpenAPI Contracts & DB Schemas]
                 │
                 ▼
[Step 6: Execute Flutter Preview (`flutter run -d chrome`)]
                 │
                 ▼
[Step 7: Simulate Docker & Nginx Container Deployment]
                 │
                 ▼
[Step 8: Emit FACTORY_SIMULATION_STATUS.md]
```

## Validation Assertions Checklist

- [x] Assertion 1: `PROJECT_ANALYSIS.md` accurately detects React, ASP.NET Core, Python FastAPI, Flutter, and PostgreSQL.
- [x] Assertion 2: `project-analyzer-agent` makes ZERO code mutations during analysis.
- [x] Assertion 3: `factory-orchestrator-agent` assigns 5 specialized tech agents matching stack rules.
- [x] Assertion 4: OpenAPI spec in `contracts/api-contracts/v1/` validates status HTTP 200 OK schemas.
- [x] Assertion 5: Flutter web preview command (`flutter run -d chrome`) is documented and executable in `mobile/`.
- [x] Assertion 6: Docker compose setup routes Nginx gateway traffic to backend and AI containers correctly.
