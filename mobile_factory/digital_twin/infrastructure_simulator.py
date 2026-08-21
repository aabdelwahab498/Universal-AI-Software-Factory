"""
Infrastructure Simulator (v1.0.0)
Simulates infrastructure capacity, container orchestration, and multi-technology component scaling:
Docker, Kubernetes, Load Balancers, Redis, RabbitMQ, Kafka, PostgreSQL, FastAPI, ASP.NET,
Flutter Backend APIs, and React Web APIs.
"""

from __future__ import annotations
import math
from typing import Dict, Any
from mobile_factory.digital_twin.models import DigitalTwin, SimulationScenario, InfrastructureSimulation


class InfrastructureSimulator:
    """
    Simulates containerized cloud infrastructure and backend stack performance.
    """

    def simulate_infrastructure(
        self,
        twin: DigitalTwin,
        scenario: SimulationScenario
    ) -> InfrastructureSimulation:
        """
        Calculates infrastructure capacity, component latencies, and container topology.
        """
        users = scenario.target_concurrent_users
        
        # Kubernetes & Docker replica scaling calculation
        # Rule of thumb: 1 pod handles ~1500 concurrent active connections
        pods_count = max(2, math.ceil(users / 1500.0))
        containers_count = pods_count * 2  # App container + sidecar proxy
        
        # Scaling throughput
        throughput_rps = float(users * 3.5)
        
        # Component telemetry simulations
        redis_hit_rate = round(max(70.0, min(99.0, 95.0 - (users / 500000.0))), 2)
        rabbitmq_depth = int(max(0, (users / 100.0) - 50))
        kafka_mbps = round(max(5.0, (users * 0.005)), 2)
        postgres_iops = round(max(500.0, users * 0.5), 2)
        
        # Technology-specific P99 Latency Simulations under load
        load_factor = math.log10(max(10, users)) / 3.5
        fastapi_p99 = round(20.0 * load_factor, 2)
        aspnet_p99 = round(15.0 * load_factor, 2)
        flutter_p99 = round(25.0 * load_factor, 2)
        react_p99 = round(18.0 * load_factor, 2)
        
        # Max supported concurrency before total degradation
        max_users = pods_count * 2000

        return InfrastructureSimulation(
            docker_containers_count=containers_count,
            kubernetes_pods_count=pods_count,
            scaling_throughput_rps=throughput_rps,
            load_balancer_health=0.999 if pods_count > 1 else 0.95,
            redis_hit_rate_pct=redis_hit_rate,
            rabbitmq_queue_depth=rabbitmq_depth,
            kafka_throughput_mbps=kafka_mbps,
            postgresql_iops=postgres_iops,
            fastapi_p99_ms=fastapi_p99,
            aspnet_p99_ms=aspnet_p99,
            flutter_backend_p99_ms=flutter_p99,
            react_api_p99_ms=react_p99,
            max_supported_concurrent_users=max_users
        )
