# Digital Twin Simulation Guide (v0.20.2)

## Overview

The `DigitalTwinSimulator` simulates the full project lifecycle prior to committing real compute or AI token resources. It evaluates team capacity, architecture bottlenecks, security risks, and deployment hazards to ensure a high probability of success.

## Simulation Output Metrics

* **Predicted Duration**: Estimated timeline in days.
* **Predicted Cost**: Total AI token and compute infrastructure cost.
* **Quality Score**: Target architectural and code quality rating (0-100).
* **Probability of Success**: Projected completion probability.
* **Bottleneck & Risk Audit**:
  - Team Capacity Bottlenecks
  - Architectural Weaknesses
  - Security Vulnerability Hazards
  - Cloud Deployment Ingress Risks

## Usage Example

```python
from factory_company import DigitalTwinSimulator

twin = DigitalTwinSimulator()
result = twin.run_digital_twin_simulation(
    project_name="Mishkat",
    scope_summary={"epics": 5},
    complexity="MEDIUM"
)

print("Simulation Passed:", result.simulation_passed)
print("Probability of Success:", result.probability_of_success, "%")
print("Predicted AI Cost: $", result.predicted_cost_usd)
print("Predicted Bottlenecks:", result.team_bottlenecks)
```
