# Workflow Runtime Guide (v0.20.1)

## Overview

The `WorkflowRuntime` is a generic control engine for executing multi-step engineering pipelines with support for sequential, parallel, conditional, loop, retry, and saga-style compensation / rollback execution.

## Supported Control Patterns

1. **Sequential**: Steps executed serially in order.
2. **Parallel**: Steps executed concurrently via `asyncio.gather`.
3. **Conditional**: Steps evaluated against dynamic predicate functions.
4. **Retry**: Failed steps automatically retried up to `max_retries` with exponential backoff.
5. **Rollback & Compensation**: On unhandled step failure, all completed steps with registered `compensation_action` callbacks execute in reverse.
6. **Checkpointing & Pause/Resume**: State snapshot saved per step allowing pause and resumption.

## Workflow Execution Example

```python
from factory-engineering.engineering_os import WorkflowRuntime, WorkflowStep, StepType
import asyncio

wf_rt = WorkflowRuntime()

# Define actions and compensations
def build_backend(ctx):
    return {"backend_built": True}

def rollback_backend(ctx):
    print("Rolling back backend build...")

step1 = WorkflowStep(
    step_id="step-1",
    name="Build Backend",
    action=build_backend,
    compensation_action=rollback_backend
)

wf = wf_rt.create_workflow("Deploy Pipeline", steps=[step1])
res = asyncio.run(wf_rt.execute_workflow(wf.workflow_id))
```
