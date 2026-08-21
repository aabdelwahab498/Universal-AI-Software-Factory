# Founder Command Center Guide (v0.20.1)

## Overview

The `FounderCommandCenter` is the unified operating console for solo founders running autonomous software companies. It provides full real-time visibility into organization health, active virtual departments, resource limits, AI costs, DORA telemetry metrics, and knowledge graphs.

## Console Telemetry Components

1. **Company Status**: Overall operational state (`OPERATIONAL`, `PAUSED`, `MAINTENANCE`).
2. **Active Organization**: Current virtual departments, capacity, and active agent workforce count.
3. **Resource Utilization**: Parallel tasks count, compute utilization, LLM token consumption, and budget caps.
4. **AI Economics**: Real-time spending, estimated human engineering savings, monthly burn rate, and project ROI.
5. **Telemetry Metrics**: DORA metrics (Lead Time, Cycle Time, CFR, MTTR), Sprint Velocity, AI Confidence Score, and Engineering Health Score.
6. **Graph Summaries**: Nodes and edges count across Knowledge, Capability, and Dependency graphs.

## Querying the Console

```python
from factory-engineering.engineering_engine import EngineeringEngine

engine = EngineeringEngine()
engine.create_product("Mishkat", "AI Quran learning platform")

console = engine.get_founder_console()

print(console["company_status"])
print(console["telemetry_metrics"]["engineering_health_score"])
print(console["ai_economics"]["total_spending_usd"])
```
