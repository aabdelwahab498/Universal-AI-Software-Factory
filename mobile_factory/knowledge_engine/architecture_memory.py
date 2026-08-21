"""
Architecture Memory (v1.0.0)
Remembers successful architectural styles and patterns:
DDD, CQRS, Vertical Slice, Microservices, Modular Monolith, Event-Driven, Serverless, and Hybrid.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import ArchitectureKnowledge


class ArchitectureMemory:
    """
    Stores and retrieves historical architecture patterns and performance benchmarks.
    """

    def __init__(self) -> None:
        self.architectures: Dict[str, ArchitectureKnowledge] = {}
        # Pre-seed with baseline patterns
        self._seed_baselines()

    def _seed_baselines(self) -> None:
        patterns = [
            ArchitectureKnowledge("arch_microservices", "Microservices", "Decoupled domain services", ["API Gateway", "Auth Service", "Core Service"], 0.95, 45.0, 0.95),
            ArchitectureKnowledge("arch_event_driven", "Event Driven", "Asynchronous messaging with Kafka", ["Event Broker", "Producers", "Consumers"], 0.92, 35.0, 0.98),
            ArchitectureKnowledge("arch_ddd_cqrs", "DDD CQRS", "Domain Driven Design with CQRS", ["Command Handler", "Query Model", "Aggregate"], 0.96, 25.0, 0.90),
            ArchitectureKnowledge("arch_monolith", "Modular Monolith", "Unified codebase with strict module boundaries", ["Core Module", "Shared DB"], 0.88, 60.0, 0.75)
        ]
        for p in patterns:
            self.store_architecture(p)

    def store_architecture(self, arch: ArchitectureKnowledge) -> None:
        self.architectures[arch.arch_id] = arch

    def get_best_architecture_for_scale(self, target_users: int) -> ArchitectureKnowledge:
        if target_users >= 100000:
            return self.architectures.get("arch_event_driven", self.architectures["arch_microservices"])
        return self.architectures.get("arch_microservices", self.architectures["arch_monolith"])

    def list_all_architectures(self) -> List[ArchitectureKnowledge]:
        return list(self.architectures.values())
