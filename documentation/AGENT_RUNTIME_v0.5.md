# Factory Agent Runtime Layer Technical Specification (`v0.5.0`)

**Status**: `OPERATIONAL & COMPLETED`  
**Module**: Universal AI Software Factory — Agent Runtime Layer  
**Target Release**: `v0.5.0`  
**Parent RFC Document**: [FACTORY_RUNTIME_ARCHITECTURE.md](file:///c:/Users/USER/Universal-AI-Software-Factory/documentation/FACTORY_RUNTIME_ARCHITECTURE.md)  

---

## 1. Overview & Objectives

The **Factory Agent Runtime Layer (`v0.5.0`)** provides a fully decoupled, provider-agnostic execution environment responsible for agent discovery, registration, lifecycle management, capability matching, path-based access control, context isolation, session tracking, agent-to-agent messaging, execution routing, and hot reloading.

In strict compliance with the Architecture RFC, the Agent Runtime contains **ZERO provider-specific LLM code** (no OpenAI, no Gemini, no Claude, no Ollama). It communicates exclusively through the abstract `BaseProvider` and `BaseAgent` protocols, allowing the factory to scale to 50+, 100+, or unlimited specialized agents without architectural changes.

---

## 2. Implemented Components (`factory-runtime/agent_runtime/`)

```
factory-runtime/
├── agent_runtime/
│   ├── __init__.py               # Package exports
│   ├── agent_manager.py          # Master AgentManager facade & telemetry aggregator
│   ├── agent_registry.py         # Dynamic AgentRegistry & AgentMetadata models
│   ├── capability_matcher.py     # CapabilityMatcher confidence scoring (0.0 to 1.0) & fallback
│   ├── lifecycle_manager.py      # LifecycleManager state machine & validation
│   ├── permission_manager.py     # PermissionManager path-based access control
│   ├── context_manager.py        # ContextManager isolated memory contexts
│   ├── session_manager.py        # SessionManager session recording & state restoration
│   ├── communication_bus.py     # AgentCommunicationBus decoupled messaging
│   ├── execution_router.py       # ExecutionRouter task routing without provider logic
│   └── agent_loader.py           # AgentLoader hot-reloading & health checks
```

---

## 3. Subsystem Architecture & Capabilities

### 3.1 Dynamic Agent Registry (`agent_registry.py`)
- Automatically discovers agents from markdown definitions in `agents/` (`architect-agent.md`, `backend-agent.md`, `frontend-agent.md`, etc.).
- Metadata fields: `id`, `name`, `version`, `description`, `role`, `capabilities`, `permissions`, `priority`, `supported_tasks`, `supported_projects`, `health`, `status`.

### 3.2 Intelligent Capability Matcher (`capability_matcher.py`)
- Evaluates task node requirements against registered agent capabilities.
- Calculates a normalized **Confidence Score** ($0.0 - 1.0$) based on direct ID match, capability overlap, priority weight, and availability/health penalties.
- Triggers automatic fallback agent routing (`factory-orchestrator-agent`) if no score exceeds the threshold ($0.3$).

### 3.3 Agent Lifecycle State Machine (`lifecycle_manager.py`)
- Supported Lifecycle States:  
  `REGISTERED` $\rightarrow$ `LOADED` $\rightarrow$ `IDLE` $\rightarrow$ `BUSY` $\rightarrow$ `WAITING` $\rightarrow$ `PAUSED` $\rightarrow$ `COMPLETED` $\rightarrow$ `FAILED` $\rightarrow$ `RESTARTING` $\rightarrow$ `DISABLED` $\rightarrow$ `SHUTDOWN`.
- Validates state transitions, raising `InvalidAgentTransitionError` on illegal operations.

### 3.4 Path-Based Permission Manager (`permission_manager.py`)
- Enforces path boundaries per agent: `read_paths`, `write_paths`, `execute_paths`, `forbidden_paths`.
- Checks paths prior to execution and raises `PermissionDeniedError` on forbidden access attempts.

### 3.5 Isolated Context Manager (`context_manager.py`)
- Maintains independent `AgentContext` instances storing execution context, memory references, project, workflow, current task, metadata, and conversation state.
- Prevents cross-agent memory contamination or global mutable state leakage.

### 3.6 Session Manager (`session_manager.py`)
- `AgentSession` tracks session duration, tasks executed, failures, retries, output artifacts, and logs.
- Supports session state restoration via `restore_session()`.

### 3.7 Decoupled Communication Bus (`communication_bus.py`)
- Message types: `REQUEST`, `RESPONSE`, `BROADCAST`, `EVENT`, `NOTIFICATION`, `HEARTBEAT`.
- Enables indirect agent-to-agent messaging without direct class references.

### 3.8 Execution Router (`execution_router.py`)
- Decouples Execution Engine (`TaskExecutor`) from agent dispatch.
- Performs capability matching, permission checks, lifecycle state transitions, and invokes `BaseAgent.execute()`.

### 3.9 Hot-Reloading Agent Loader (`agent_loader.py`)
- Scans `agents/` on-the-fly, updates registry, and executes health checks without restarting the runtime engine.

---

## 4. Sequence Diagram

```mermaid
sequenceDiagram
    participant ExecEngine as TaskExecutor
    participant Router as ExecutionRouter
    participant Matcher as CapabilityMatcher
    participant Perms as PermissionManager
    participant Agent as BaseAgent
    participant Bus as EventBus

    ExecEngine->>Router: route_and_execute(node, context)
    Router->>Matcher: match_agent(node)
    Matcher-->>Router: MatchResult (confidence_score, agent_id)
    Router->>Perms: validate_path_access(agent_id, path, "write")
    Perms-->>Router: Path Allowed
    Router->>Bus: publish(AgentBusy)
    Router->>Agent: execute(task_input, context)
    Agent-->>Router: Execution Output
    Router->>Bus: publish(AgentIdle)
    Router-->>ExecEngine: Return Standardized Payload
```

---

## 5. Verification & Testing Results

Automated test suite in [tests/test_agent_runtime.py](file:///c:/Users/USER/Universal-AI-Software-Factory/tests/test_agent_runtime.py):

```bash
python -m unittest discover -s tests
```

### Test Coverage Summary
- `test_agent_discovery_and_registry`: PASSED
- `test_capability_matcher_and_confidence_scoring`: PASSED
- `test_fallback_agent_selection`: PASSED
- `test_lifecycle_manager_transitions`: PASSED
- `test_permission_manager_path_validation`: PASSED
- `test_context_manager_isolation`: PASSED
- `test_session_manager_session_restore`: PASSED
- `test_communication_bus_messaging`: PASSED
- `test_execution_router_dispatch`: PASSED
- `test_agent_loader_hot_reload`: PASSED
- `test_agent_manager_telemetry`: PASSED
- `test_event_bus_agent_notifications`: PASSED
- `test_full_agent_runtime_integration`: PASSED
- **Total Test Suite**: **41 Passed / 0 Failed (100% Pass Rate)**

---

## 6. Versioning Roadmap

The Agent Runtime Layer (`v0.5.0`) completes the agent management fabric:
- **Target Runtime v0.6.0**: Model Provider Layer, Provider Router, and Abstract Driver Adapter System.
