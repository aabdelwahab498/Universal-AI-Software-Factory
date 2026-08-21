# Multi-Agent Orchestration Guide (v0.20.6 Workforce Engine)

## Overview

The **Multi-Agent Orchestration Transformation (v0.20.6)** converts isolated agent runs into a **Collaborative Autonomous Engineering Workforce** capable of planning, delegating, communicating, approving, and retro-evaluating software engineering projects.

## Architecture

```
                       Task Orchestrator Engine (`task_orchestrator.py`)
                                       │
 ┌──────────────────────┬──────────────┴───────────────┬────────────────────────┐
 │ Agent Roles          │ Agent Message Bus            │ Governance Gates       │ Quality Loop           │
 │ (`agent_roles.py`)   │ (`agent_message_bus.py`)     │ (`approval_gates.py`)  │ (`quality_governance`) │
 └──────────────────────┴──────────────────────────────┴────────────────────────┴────────────────────────┘
```

## 1. 6 Core Engineering Agent Roles

1. **Product Analyst Agent (`product_analyst`)**: Requirements analysis, user stories, acceptance criteria.
2. **Solution Architect Agent (`solution_architect`)**: Architecture design, tech stack selection, ADRs.
3. **Backend Engineer Agent (`backend_engineer`)**: APIs, database schemas, server logic.
4. **Frontend Engineer Agent (`frontend_engineer`)**: UI views, frontend architecture, styling.
5. **QA Engineer Agent (`qa_engineer`)**: Test suites, quality validation, coverage.
6. **Security Reviewer Agent (`security_reviewer`)**: Vulnerability scans, OWASP compliance audits.

## 2. Task Orchestration & DAG Execution

```python
from orchestration import TaskOrchestratorEngine, TaskState

orchestrator = TaskOrchestratorEngine()
tasks = orchestrator.plan_project_workflow(
    project_id="proj-mishkat",
    project_name="Mishkat AI Platform",
    requirements="Build scalable AI SaaS workspace"
)

# Fetch executable tasks (no pending dependencies)
executable = orchestrator.get_executable_tasks("proj-mishkat")
print("Next executable task:", executable[0].name)
```

## 3. Agent Message Bus & Shared Context Network

```python
from orchestration import AgentMessageBus

bus = AgentMessageBus()
msg = bus.publish_message(
    project_id="proj-mishkat",
    sender_role="product_analyst",
    recipient_role="solution_architect",
    topic="CONTEXT",
    content={"prd_summary": "High performance microservices architecture required."}
)

ctx = bus.get_shared_context("proj-mishkat")
print("Shared Context:", ctx)
```

## 4. Human Approval Governance Checkpoints

```python
from orchestration import GovernanceApprovalEngine, ApprovalGateType

gov = GovernanceApprovalEngine()
gate = gov.create_gate(
    project_id="proj-mishkat",
    gate_type=ApprovalGateType.ARCHITECTURE,
    title="Architecture Review",
    description="Review solution architect design before backend implementation."
)

gov.submit_decision(gate.gate_id, approved=True, approver="Founder")
```
