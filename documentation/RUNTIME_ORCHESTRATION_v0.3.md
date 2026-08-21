# Factory Runtime Orchestration Technical Specification (`v0.3.0`)

**Status**: `OPERATIONAL & COMPLETED`  
**Module**: Universal AI Software Factory — Runtime Brain (Planning & Orchestration Layer)  
**Target Release**: `v0.3.0`  
**Parent RFC Document**: [FACTORY_RUNTIME_ARCHITECTURE.md](file:///c:/Users/USER/Universal-AI-Software-Factory/documentation/FACTORY_RUNTIME_ARCHITECTURE.md)  

---

## 1. Overview & Objectives

The **Factory Runtime Orchestration Engine (`v0.3.0`)** introduces the **Runtime Brain** for the Universal AI Software Factory. It provides graph-based execution planning, workflow loading from markdown specifications, dependency resolution, topological DAG sorting, cycle detection, priority scheduling queues, and orchestrator state machine coordination.

In strict compliance with the Architecture RFC and security guardrails, Runtime v0.3 is a **Planning and Coordination Engine Only** — it does NOT execute live LLM provider API calls or worker execution loops, which are reserved for Runtime v0.4.

---

## 2. Implemented Components (`factory-runtime/`)

```
factory-runtime/
├── models/
│   └── workflow_graph.py         # WorkflowNode, WorkflowEdge, WorkflowGraph models
├── orchestrator/
│   ├── orchestrator.py           # RuntimeOrchestrator master planning coordinator
│   ├── execution_planner.py      # ExecutionPlanner feature & workflow task planner
│   ├── workflow_loader.py        # Dynamic markdown workflow specification parser
│   └── dependency_resolver.py    # Prerequisite & capability dependency resolver
├── scheduler/
│   ├── dag_engine.py             # DAGEngine (Topological Sort, Cycle Detection, Parallel Layers)
│   ├── priority_queue.py         # Heap-based PriorityTaskQueue
│   └── scheduler.py              # RuntimeScheduler (FIFO, Priority, Dependency policies)
├── queue/
│   └── execution_queue.py        # QueueItem & ExecutionQueue preparation
└── events/
    └── event_bus.py              # Extended EventBus with Orchestration Event Types
```

---

## 3. Component Details & Capabilities

### 3.1 Workflow Graph Model (`models/workflow_graph.py`)
- `WorkflowNode`: Represents an execution node with `id`, `name`, `agent`, `dependencies`, `capabilities`, `priority` (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), `estimated_duration`, `retry_policy`, and `status`.
- `WorkflowEdge`: Directed relationship link between prerequisite and target nodes.
- `WorkflowGraph`: Validates graph structure, queries dependencies/dependents, and exports structural JSON topology.

### 3.2 Dynamic Workflow Loader (`orchestrator/workflow_loader.py`)
- Dynamically loads and parses any markdown workflow file from `factory-core/workflows/*.md` without requiring Python code changes.
- Pre-tested against: `feature_development.md`, `security_review.md`, `release_process.md`, `bug_fixing.md`, `code_review.md`, `deployment_process.md`, `import_project.md`, `project_onboarding.md`.

### 3.3 Dependency Resolver (`orchestrator/dependency_resolver.py`)
- Infers required agent capabilities (`architecture_design`, `backend_development`, `frontend_development`, `database_migrations`, `security_audit`, `quality_assurance`) and priority levels.
- Resolves implicit task sequences into explicit dependency edges.

### 3.4 Execution Planner (`orchestrator/execution_planner.py`)
- Synthesizes feature requirements into structured `ExecutionPlan` instances.
- Applies standard enterprise pipeline ordering:  
  **Architecture** $\rightarrow$ **Database** $\rightarrow$ **Backend** $\rightarrow$ **Frontend** $\rightarrow$ **Security Audit** $\rightarrow$ **QA Testing** $\rightarrow$ **Release Sign-off**.

### 3.5 DAG Engine & Cycle Detection (`scheduler/dag_engine.py`)
- **Topological Sorting**: Uses Kahn's algorithm to resolve strict execution ordering.
- **Cycle Detection**: DFS graph coloring algorithm that identifies circular dependencies and raises `CycleDetectedError`.
- **Parallel Layer Grouping**: Groups non-interdependent nodes into parallel execution stages.

### 3.6 Priority Queue & Scheduler (`scheduler/priority_queue.py` & `scheduler/scheduler.py`)
- **Priority Queue**: Heap-based task queue prioritizing tasks by urgency score (`CRITICAL`=100 down to `LOW`=25).
- **RuntimeScheduler**: Supports `FIFO`, `PRIORITY`, and `DEPENDENCY` scheduling policies to populate the `ExecutionQueue`.

### 3.7 Master Orchestrator (`orchestrator/orchestrator.py`)
- Coordinates the complete planning pipeline: Context Generation $\rightarrow$ Workflow Parsing $\rightarrow$ Execution Plan Synthesis $\rightarrow$ DAG Construction $\rightarrow$ Queue Scheduling $\rightarrow$ Checkpoint Saving.
- Emits runtime events: `WorkflowLoaded`, `ExecutionPlanned`, `DAGBuilt`, `TasksScheduled`, `QueueCreated`, and `PlanningCompleted`.

---

## 4. Verification & Testing

Automated test suite in [tests/test_factory_orchestration.py](file:///c:/Users/USER/Universal-AI-Software-Factory/tests/test_factory_orchestration.py):

```bash
python -m unittest discover -s tests
```

### Test Coverage Summary
- `test_workflow_loader`: Validates dynamic markdown workflow parsing and agent inference.
- `test_dependency_resolver_and_planner`: Validates 7-stage feature task generation.
- `test_dag_engine_topological_sort_and_parallel_layers`: Validates Kahn's sort and multi-stage parallel grouping.
- `test_dag_engine_cycle_detection`: Validates detection of circular graph cycles (`CycleDetectedError`).
- `test_priority_task_queue`: Validates priority heap ordering (`CRITICAL` > `MEDIUM` > `LOW`).
- `test_runtime_scheduler`: Validates dependency-aware queue generation.
- `test_runtime_orchestrator_full_planning_flow`: Validates end-to-end planning flow, event publication, and checkpoint file creation.
- **Total Test Suite**: **21 Passed / 0 Failed (100% Pass Rate)**

---

## 5. Next Milestone

The Factory Runtime Brain (`v0.3.0`) is ready for Phase 3 integration:
- **Runtime v0.4 Target**: Implement the Task Execution Engine, Worker Pools, and Live LLM Provider Drivers.
