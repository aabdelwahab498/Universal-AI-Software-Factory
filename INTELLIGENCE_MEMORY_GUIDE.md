# Intelligence Memory Guide (v0.20.5 Persistent Intelligence Engine)

## Overview

The **Persistent Intelligence & Memory Engine (v0.20.5)** converts the Universal AI Software Factory into a **Learning Intelligent Runtime** that remembers past decisions, avoids previous failure modes, and continuously improves over time.

## Intelligence Subsystem Topology

```
                  Persistent Intelligence Memory (`persistent_memory.py`)
                                   │
 ┌──────────────────────┬──────────┴───────────┬────────────────────────┐
 │ Knowledge Context    │ Decision Memory      │ Relational Graph       │ Agent Feedback Loop   │
 │ (`context_retrieval`)│ (`decision_memory`)  │ (`knowledge_graph.py`) │ (`agent_feedback.py`) │
 └──────────────────────┴──────────────────────┴────────────────────────┴───────────────────────┘
```

## 1. Pre-Execution Context Retrieval

Before invoking any agent, the `KnowledgeContextEngine` queries past decisions, patterns, failures, and guidelines to construct enriched LLM prompt contexts:

```python
from intelligence import KnowledgeContextEngine

engine = KnowledgeContextEngine()
ctx = engine.assemble_context(
    agent_name="ArchitectAgent",
    raw_prompt="Design a FastAPI microservice with PostgreSQL and Redis.",
    project_id="proj-mishkat"
)

print(ctx.assembled_prompt)
```

## 2. Decision Records (ADRs) with Confidence Scoring

```python
from intelligence import DecisionMemoryManager

dmm = DecisionMemoryManager()
adr = dmm.record_decision(
    project_id="proj-mishkat",
    decision_name="PostgreSQL Schema Selection",
    reason="Structured relational integrity and JSONB support required",
    alternative_options=["MongoDB", "MySQL"],
    chosen_solution="PostgreSQL",
    confidence_score=0.92,
    impact="HIGH"
)

print("ADR Confidence Score:", adr.confidence_score)
```

## 3. Agent Self-Improvement Loop

```python
from intelligence import AgentSelfImprovementLoop

loop = AgentSelfImprovementLoop()
eval_res = loop.evaluate_execution_run(
    execution_id="exec-101",
    project_id="proj-mishkat",
    agent_name="ArchitectAgent",
    success=True,
    duration=1.4,
    cost_usd=0.002
)

print("Quality Score:", eval_res.quality_score)
print("Recommendations:", eval_res.improvement_recommendations)
```
