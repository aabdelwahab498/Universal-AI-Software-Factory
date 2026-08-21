# Runtime Execution Guide (v0.20.4 Production Runtime Engine)

## Overview

The **Production Runtime Transformation Sprint (v0.20.4)** converts the Universal AI Software Factory from an in-memory simulation into an executable, persistent runtime backbone.

## Key Runtime Architecture Components

```
User / REST Client
       │
 FastAPI HTTP Server (`factory-runtime/api/app.py`)
       │
 Factory Execution Engine (`factory-runtime/execution/execution_engine.py`)
       │
 ┌──────────────────────┬────────────────────────┬────────────────────────┐
 │ Executable Workers   │ LLM Provider Router    │ Persistent DB Store    │
 │(`agent_worker.py`)   │ (`llm_router.py`)      │(`persistent_store.py`) │
 └──────────────────────┴────────────────────────┴────────────────────────┘
```

## Running the FastAPI REST Server

### In Python / Uvicorn

```bash
uvicorn factory-runtime.api.app:app --host 0.0.0.0 --port 8000 --reload
```

### Python API Usage Example

```python
from api import create_project, execute_project, get_execution, health_check
from api.schemas import CreateProjectRequest

# 1. Health Check
print(health_check())

# 2. Register Project
project = create_project(CreateProjectRequest(
    name="Mishkat AI",
    vision="Quranic learning & voice analytics platform",
    domain="EdTech Products"
))

# 3. Trigger Job Execution
execution = execute_project(project["project_id"])
print("Execution Status:", execution["status"])
print("Execution Logs:", execution["logs"])
```
