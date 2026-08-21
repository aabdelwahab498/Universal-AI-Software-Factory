# Universal AI Software Factory - Workspace & Developer Operating Environment v0.14.0

## Overview

The **Factory Workspace & Developer Operating Environment (v0.14.0)** introduces a comprehensive IDE and developer operating environment for the Universal AI Software Factory. It acts as the primary user interface of the software factory, built completely as an additive layer on top of the **Control Plane (v0.13.0)**.

The Workspace enforces strict architectural isolation: it communicates **exclusively** with `ControlEngine` via `WorkspaceAPI` and has **zero direct dependencies** on underlying runtime engines (`ExecutionEngine`, `KnowledgeEngine`, `SecurityEngine`, `EvolutionEngine`, or Provider drivers).

---

## Workspace Structure (`factory-workspace/`)

```
factory-workspace/
├── __init__.py
├── workspace_api.py            # Exclusive API boundary to ControlEngine (v0.13)
├── workspace_manager.py        # Workspace lifecycle, project switching & metadata
├── workspace_session.py        # Active session state & persistence (.factory_workspace_session.json)
├── project_explorer.py        # Intelligent tree explorer for 11 categories
├── command_center.py          # Universal command dispatch interface
├── workspace_router.py         # Message & event router between UI and WorkspaceAPI
├── ai_console.py               # Natural language AI interaction console
├── activity_center.py          # Active background operations & timeline log
├── notification_center.py      # Severity-based system notification collector
├── output_console.py           # Unified runtime logs console (Agent, Exec, Provider, Sec, Sys)
├── terminal_manager.py         # Virtual terminal session tabs & command history
├── task_dashboard.py           # Task queues & worker pool status
├── workflow_dashboard.py       # DAG visualization, node states & critical path
├── agent_dashboard.py          # Agent state, health & capability telemetry
├── provider_dashboard.py       # AI Provider latency, cost, failover & token usage
├── security_dashboard.py       # Security alerts, risk score, compliance & secrets
├── evolution_dashboard.py      # Self-improvement history, A/B experiments & benchmarks
├── project_dashboard.py        # Requirements, specs, DB, API & release progress
├── runtime_dashboard.py        # Live OS telemetry, memory, CPU, errors & warnings
├── logs_dashboard.py           # Aggregated log exploration & query filtering
├── metrics_dashboard.py        # Throughput, latency percentiles & success rates
├── settings_manager.py        # Workspace settings read/write & import/export
├── preferences.py             # User themes (dark/light), typography & layout defaults
├── shortcuts.py               # Keyboard keybinding mappings & custom rebindings
├── layout_manager.py          # Resizable grid/flex layout presets (Default, Debug, Analytics, Focus)
├── panel_manager.py           # Dockable panel visibility & docking manager
├── window_manager.py          # Viewport, multi-window & split pane states
├── command_palette.py         # Quick command fuzzy search & execution
├── search_engine.py           # Unified workspace search engine
└── navigation_history.py      # Viewport back/forward navigation stack
```

---

## Key Features & Components

### 1. Workspace API (`workspace_api.py`)
- Acts as the sole entry point for all workspace components.
- Communicates only with `ControlEngine`.
- Exposes system health, service discovery, architecture topology, TaskGovernor checks, resource telemetry, event publishing/subscription, and environment settings.

### 2. Workspace Manager & Session (`workspace_manager.py`, `workspace_session.py`)
- Manages workspace opening, closing, project switching, and session restoration.
- Automatically persists session state (active tabs, opened files, layout preset, recent projects) to `.factory_workspace_session.json`.

### 3. Intelligent Project Explorer (`project_explorer.py`)
Categorizes workspace entities into 11 distinct buckets:
- **Folders**, **Projects**, **Specifications**, **Agents**, **Plugins**, **Providers**, **Workflows**, **Documentation**, **Generated Artifacts**, **Knowledge Index**, **Snapshots**.
- Supports search, filtering, bookmarks, and favorites.

### 4. AI Interaction Console (`ai_console.py`)
- Natural language command interpretation.
- Triggers workflow executions, asks project questions, inspects architecture topology, generates specifications, launches agents, and tracks task execution progress.

### 5. Universal Command Center (`command_center.py`)
Dispatches core enterprise commands through `ControlEngine` governance:
- `Create Project`, `Generate Backend`, `Generate Frontend`, `Deploy`, `Run Tests`, `Analyze Architecture`, `Review Security`, `Optimize Performance`, `Rebuild Knowledge Index`, `Run Evolution Cycle`.

### 6. Specialist Dashboards
10 dedicated telemetry and management dashboards:
- **Runtime Dashboard**: Live agents, active workflows, queue depth, CPU, Memory, errors/warnings.
- **Agent Dashboard**: All agents, status, health score, capabilities, assigned tasks, performance.
- **Provider Dashboard**: Provider drivers, latency ms, cost USD, token usage, failover matrix.
- **Workflow Dashboard**: DAG visualizer, completed/running/waiting nodes, critical path calculation.
- **Security Dashboard**: Security alerts, overall risk score, compliance, secrets, audit events.
- **Evolution Dashboard**: Self-improvement history, A/B experiments, benchmark scores, learning memory.
- **Project Dashboard**: Requirements, specifications, DB schema, API endpoints, release progress.
- **Task Dashboard**: Task queues, worker pool utilization, task history.
- **Logs Dashboard**: Multi-channel log querying and distribution counts.
- **Metrics Dashboard**: Requests/sec, latency percentiles (P50/P90/P95/P99), success rates.

### 7. IDE Layout & User Customization
- **LayoutManager**: Dockable layout presets (`Default`, `Debugging`, `Analytics`, `Focus Mode`).
- **PanelManager**: Docking states for Left Sidebar, Right Sidebar, Bottom Panel, and Main Editor split.
- **CommandPalette**: Fuzzy match quick launcher for commands (`Ctrl+Shift+P`).
- **UserPreferences & Shortcuts**: Theme switching (`dark`/`light`), custom font size, shortcut rebinding.

---

## Verification & Testing

Validated via `tests/test_workspace.py`:
- Workspace boot/shutdown lifecycle.
- Zero-coupling Workspace API isolation.
- Dashboard telemetry rendering.
- Universal command dispatching & TaskGovernor approval.
- Session persistence and restoration.
- Panel, window, layout, and command palette management.
