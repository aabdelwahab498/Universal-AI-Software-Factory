# Corporate Decision Engine Guide (v0.20.3)

## Overview

The `CorporateDecisionEngine` enforces an 11-stage decision pipeline for all strategic corporate initiatives.

## 11-Stage Pipeline Stages

1. **Problem Analysis**: Defines root business challenge.
2. **Impact Analysis**: Evaluates customer and business unit impact.
3. **Cost Analysis**: Calculates CapEx and monthly OpEx requirements.
4. **Risk Analysis**: Identifies technical/market risks and mitigations.
5. **Architecture Analysis**: Assesses clean microservices pattern compliance.
6. **Market Analysis**: Evaluates SOM growth and competitive barriers.
7. **Simulation**: Digital twin feasibility check.
8. **Consensus**: C-suite Executive Council vote.
9. **Approval**: Formal board authorization.
10. **Decision Record**: Persistent ADR generated.
11. **Rollback Strategy**: Enforces automated deployment recovery plan.

## Usage Example

```python
from factory_corporation import CorporateDecisionEngine

cde = CorporateDecisionEngine()
record = cde.execute_decision_pipeline(
    initiative_name="Mishkat Platform",
    problem_statement="Automate Quranic voice analytics at scale"
)

print("Decision ID:", record.decision_id)
print("Approved:", record.approved)
print("Consensus Score:", record.consensus_score, "%")
print("Rollback Strategy:", record.rollback_strategy)
```
