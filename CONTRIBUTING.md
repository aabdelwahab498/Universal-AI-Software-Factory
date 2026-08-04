# Contributing to the Universal AI Software Factory

Thank you for your interest in contributing to the Universal AI Software Factory!

## 1. How to Contribute

We welcome contributions across all factory layers:
- Adding new specialized AI agents under `agents/`.
- Adding new command workflows under `factory-core/commands/`.
- Modifying architectural or coding standards under `factory-core/standards/`.
- Enhancing infrastructure templates under `infrastructure/`.

---

## 2. Adding New AI Agents

When creating a new specialized agent in `agents/<agent-name>/`:
1. Create the required 5 governance files:
   - `ROLE.md`
   - `RESPONSIBILITIES.md`
   - `PERMISSIONS.md` (Must specify allowed and forbidden file paths)
   - `WORKFLOW.md`
   - `QUALITY_RULES.md`
2. Update agent registries in `README.md`, `documentation/FACTORY_ARCHITECTURE.md`, and `FACTORY_STATUS.md`.

---

## 3. Adding New Workflows & Commands

When creating a new command workflow in `factory-core/commands/`:
1. Define Purpose, Required Agents, Input, Workflow Steps, Output, and Quality Checks.
2. Register command in `README.md` and `COMMAND_CENTER_STATUS.md`.

---

## 4. Modifying Factory Standards

When updating standards in `factory-core/standards/`:
1. Ensure changes comply with `enterprise-stack-policy.md`.
2. Update `technology_decision_matrix.md` if adding or deprecating a framework.

---

## 5. Documentation Synchronization Requirements

**Mandatory Rule**: Every pull request that introduces an agent, command, workflow, or policy MUST update:
- `README.md`
- `FACTORY_STATUS.md`
- Relevant architecture and onboarding manuals.

Run the `factory-quality-inspector-agent` to verify zero documentation drift prior to opening a PR.

---

## 6. Quality Gate Requirements

Before your pull request can be merged:
- All unit and integration tests must pass.
- No hardcoded secrets or exposed credentials in commits.
- Pass through all 4 Quality Gates detailed in `documentation/QUALITY_GATES.md`.
