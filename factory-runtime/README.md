# Factory Runtime Engine (v0.2.0 Foundation)

The **Factory Runtime Engine** provides the asynchronous execution infrastructure, state management, event bus, memory checkpointing, and dynamic provider/agent registries for the Universal AI Software Factory.

## Package Architecture

```
factory-runtime/
├── config/             # Runtime configuration (runtime.yaml)
├── core/               # RuntimeContext, StateManager, RuntimeMemory, CheckpointManager
├── events/             # Async EventBus & Event definitions
├── interfaces/         # BaseAgent, BaseProvider, BasePlugin, BaseDriver protocols
├── models/             # Execution models (Task, Workflow, ExecutionPlan, ExecutionResult)
├── providers/          # ProviderManager (LLM provider registration)
└── registry/           # Dynamic RuntimeRegistry for agents, capabilities, plugins
```

## Key Capabilities

- **Runtime Context & State Manager**: Tracks execution states (`Running`, `Waiting`, `Paused`, `Cancelled`, `Completed`, `Failed`) with state transition validation.
- **Checkpoint Manager**: Automatic checkpoint saving and restoration via `.factory_state.json`.
- **Async Event Bus**: Pub/Sub engine supporting `ExecutionStarted`, `TaskCreated`, `TaskCompleted`, `TaskFailed`, etc.
- **Provider Manager**: Model provider registration hub supporting Gemini, OpenAI, Claude, Azure OpenAI, OpenRouter, Ollama, vLLM, and LM Studio.
- **Dynamic Registries**: Scans workspace manifests and dynamic metadata without hardcoded parameters.
