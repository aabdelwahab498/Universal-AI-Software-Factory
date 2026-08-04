# Factory Quality Inspector Agent - Audit Workflow

```
[Trigger Factory Health Audit]
           │
           ▼
[Stage 1: Workspace Structure Audit]
           │
           ▼
[Stage 2: Agent Governance & Boundary Audit]
           │
           ▼
[Stage 3: Documentation Synchronization Audit]
           │
           ▼
[Stage 4: Enterprise Stack Policy Audit]
           │
           ▼
[Stage 5: Project Template Audit (projects/_template/)]
           │
           ▼
[Stage 6: Output FACTORY_HEALTH_REPORT.md]
```

## Audit Stages Detail

### Stage 1: Workspace Structure Audit
- Scan directory tree for 6 root folders and 11 agent directories.
- Confirm presence of command workflows in `factory-core/commands/` and memory engine files in `factory-core/memory-engine/`.

### Stage 2: Agent Governance Audit
- Verify that every agent in `agents/` has complete governance documentation.
- Verify that forbidden path rules prevent unauthorized cross-factory mutations.

### Stage 3: Documentation Synchronization Audit
- Parse `README.md`, `FACTORY_STATUS.md`, `FACTORY_ARCHITECTURE.md`, `ONBOARDING_GUIDE.md`, and status reports.
- Flag any missing links or inconsistent agent/command listings.

### Stage 4: Enterprise Stack Policy Audit
- Compare standards in `factory-core/standards/enterprise-stack-policy.md` against docker compose files, gateway configs, and template files.

### Stage 5: Project Template Audit
- Verify all 10 memory files exist in `projects/_template/` along with `SESSION_RESUME_REPORT.md`.

### Stage 6: Generate Health Report
- Write results to `FACTORY_HEALTH_REPORT.md` categorizing items under PASS, WARNINGS, and FAILURES.
