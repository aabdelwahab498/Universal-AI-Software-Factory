"""
Architecture Simulator (v1.0.0)
Simulates technical runtime behaviour of a DigitalTwin architecture including:
Latency (p50/p99), failure propagation, database lock contention, API throughput,
microservice mesh communication, queue saturation, memory/CPU allocation, and scalability limits.
"""

from __future__ import annotations
import math
from typing import Dict, Any, List
from mobile_factory.digital_twin.models import DigitalTwin, SimulationScenario, ArchitectureSimulation


class ArchitectureSimulator:
    """
    Simulates architecture performance dynamics under varying load and scenario conditions.
    """

    def simulate_architecture(
        self,
        twin: DigitalTwin,
        scenario: SimulationScenario
    ) -> ArchitectureSimulation:
        """
        Calculates simulated metrics for system architecture under specified concurrency.
        """
        users = scenario.target_concurrent_users
        arch_type = twin.architecture_type
        
        # Base latency modeling
        if arch_type == "MONOLITH":
            base_p50 = 15.0
            base_p99 = 120.0
            mesh_health = 1.0
        elif arch_type == "MICROSERVICES":
            base_p50 = 8.0
            base_p99 = 45.0
            mesh_health = 0.99
        else:  # SERVERLESS / EVENT_DRIVEN
            base_p50 = 12.0
            base_p99 = 80.0
            mesh_health = 0.98

        # Load scaling dynamics
        load_factor = math.log10(max(10, users)) / 4.0  # Normalized factor around 10k users
        
        p50_ms = round(base_p50 * load_factor, 2)
        p99_ms = round(base_p99 * (load_factor ** 1.5), 2)
        
        # Database contention & queue saturation
        db_contention = round(min(0.95, 0.05 * (users / 5000.0)), 3)
        queue_saturation = round(min(100.0, 2.0 * (users / 2000.0)), 2)
        
        # Memory and CPU scaling
        cpu_cores = round(max(2.0, 2.0 * (users / 5000.0)), 2)
        ram_mb = round(max(512.0, 512.0 * (users / 2500.0)), 2)
        
        # Failure propagation risk score
        failure_propagation = round(min(0.8, 0.02 * (load_factor ** 2)), 3)
        
        # Scalability score
        scalability_score = round(max(0.40, 1.0 - (db_contention * 0.5) - (failure_propagation * 0.3)), 3)
        
        bottlenecks = []
        if db_contention > 0.4:
            bottlenecks.append(f"High DB Connection Lock Contention ({int(db_contention * 100)}%)")
        if queue_saturation > 75.0:
            bottlenecks.append(f"Message Queue Saturation ({queue_saturation}%)")
        if p99_ms > 200.0:
            bottlenecks.append(f"API Latency P99 Degradation ({p99_ms} ms)")

        return ArchitectureSimulation(
            latency_p50_ms=p50_ms,
            latency_p99_ms=p99_ms,
            failure_propagation_score=failure_propagation,
            database_contention_index=db_contention,
            api_load_rps=float(users * 2),  # 2 requests per user per sec
            microservice_mesh_health=mesh_health,
            queue_saturation_pct=queue_saturation,
            memory_usage_mb=ram_mb,
            cpu_usage_cores=cpu_cores,
            scalability_score=scalability_score,
            bottlenecks=bottlenecks
        )
