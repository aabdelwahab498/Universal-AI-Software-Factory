# Session Memory Engine - Context Loader Spec

## Purpose
The **Context Loader** is responsible for reading, parsing, and assembling project identity, technical stack parameters, architectural maps, database schemas, and API contracts from the Project Memory System prior to initiating developer or agent turns.

## Execution Sequence

```
[Target Project Selected]
           │
           ▼
[Step 1: Read PROJECT_CONTEXT.md]  --> Load Identity & Rules
           │
           ▼
[Step 2: Read ARCHITECTURE.md]     --> Load Topology & Component Layout
           │
           ▼
[Step 3: Read API_MAP.md & Specs]  --> Load Endpoints & Contracts
           │
           ▼
[Step 4: Read DATABASE_MAP.md]     --> Load Schemas & Entities
           │
           ▼
[Step 5: Read ENVIRONMENT.md]      --> Load Environment Vars & Config Profiles
           │
           ▼
[Assembled Context Object Output]
```

## Context Loading Rules
1. **Always Verify Paths**: Ensure relative file references exist under `projects/<project-name>/`.
2. **Never Ignore Non-Negotiable Rules**: Non-negotiable rules in `PROJECT_CONTEXT.md` override agent default preferences.
3. **Parse Active ADRs**: Extract constraints from `DECISIONS.md`.
