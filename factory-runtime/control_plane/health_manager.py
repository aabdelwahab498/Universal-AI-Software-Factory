from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .service_registry import ServiceRegistry

@dataclass
class HealthScore:
    overall_score: float  # 0.0 to 100.0
    engine_scores: Dict[str, float] = field(default_factory=dict)
    healthy: bool = True
    degraded_reasons: List[str] = field(default_factory=list)

class HealthManager:
    """
    Monitors engine status, agent availability, provider drivers, and computes 0-100 factory health score.
    """
    def __init__(self, service_registry: Optional[ServiceRegistry] = None):
        self.service_registry = service_registry or ServiceRegistry()

    def evaluate_system_health(self) -> HealthScore:
        services = self.service_registry.list_services()
        if not services:
            return HealthScore(overall_score=100.0, healthy=True)

        engine_scores = {}
        degraded = []

        for s in services:
            if s.status == "healthy":
                score = 100.0
            elif s.status == "degraded":
                score = 60.0
                degraded.append(f"Subsystem '{s.service_id}' is degraded.")
            else:
                score = 0.0
                degraded.append(f"Subsystem '{s.service_id}' is offline or unhealthy.")

            engine_scores[s.service_id] = score

        overall = sum(engine_scores.values()) / len(engine_scores) if engine_scores else 100.0
        overall = round(overall, 2)

        return HealthScore(
            overall_score=overall,
            engine_scores=engine_scores,
            healthy=overall >= 80.0,
            degraded_reasons=degraded
        )
