"""
Failure Engine (v1.0.0)
Generates and injects realistic system failure scenarios into the DigitalTwin simulation:
Database Failure, Redis Failure, API Gateway Failure, Auth Failure, LLM Failure, Network Failure,
Deployment Failure, Scaling Failure, Security Incident, Memory Leak, and Deadlock.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from mobile_factory.digital_twin.models import (
    FailureScenario, FailureType, SimulationScenario, SimulationEvent
)


class FailureEngine:
    """
    Simulates fault injection and calculates system impact during simulation execution.
    """

    def generate_default_failures(self, scenario: SimulationScenario) -> List[FailureScenario]:
        """
        Generates realistic failure scenarios based on simulation constraints.
        """
        scenarios: List[FailureScenario] = []
        
        # If explicitly passed scenarios, return them
        if scenario.failure_scenarios:
            return scenario.failure_scenarios
            
        # Standard default failures generated for high-concurrency or resilience testing
        if scenario.target_concurrent_users >= 10000:
            scenarios.append(FailureScenario(
                failure_type=FailureType.DATABASE_FAILURE,
                target_component="PostgreSQL Primary Cluster",
                trigger_step=25,
                severity="CRITICAL",
                impact_duration_seconds=15.0,
                description="Primary Database Connection Pool Exhaustion & Failover Trigger."
            ))
            scenarios.append(FailureScenario(
                failure_type=FailureType.REDIS_FAILURE,
                target_component="Redis Cache Cluster",
                trigger_step=40,
                severity="HIGH",
                impact_duration_seconds=10.0,
                description="Redis Memory Limit Reached, eviction spike causing cache stampede."
            ))
            scenarios.append(FailureScenario(
                failure_type=FailureType.API_GATEWAY_FAILURE,
                target_component="API Gateway",
                trigger_step=60,
                severity="MEDIUM",
                impact_duration_seconds=5.0,
                description="Transient API Gateway rate limit throttling."
            ))
            
        return scenarios

    def evaluate_failure_impact(
        self,
        failure: FailureScenario,
        current_step: int
    ) -> Dict[str, Any]:
        """
        Evaluates the degraded metrics and impact of an active failure scenario.
        """
        is_active = (current_step >= failure.trigger_step)
        latency_penalty_ms = 0.0
        error_rate_pct = 0.0
        degraded_services = []
        
        if is_active:
            if failure.failure_type == FailureType.DATABASE_FAILURE:
                latency_penalty_ms = 450.0
                error_rate_pct = 18.5
                degraded_services.append("PostgreSQL")
            elif failure.failure_type == FailureType.REDIS_FAILURE:
                latency_penalty_ms = 120.0
                error_rate_pct = 4.2
                degraded_services.append("Redis")
            elif failure.failure_type == FailureType.API_GATEWAY_FAILURE:
                latency_penalty_ms = 85.0
                error_rate_pct = 8.0
                degraded_services.append("API Gateway")
            elif failure.failure_type == FailureType.LLM_FAILURE:
                latency_penalty_ms = 1500.0
                error_rate_pct = 12.0
                degraded_services.append("LLM Inference Engine")
            elif failure.failure_type == FailureType.MEMORY_LEAK:
                latency_penalty_ms = 300.0
                error_rate_pct = 15.0
                degraded_services.append(failure.target_component)
            elif failure.failure_type == FailureType.DEADLOCK:
                latency_penalty_ms = 2000.0
                error_rate_pct = 35.0
                degraded_services.append(failure.target_component)
            else:
                latency_penalty_ms = 100.0
                error_rate_pct = 5.0
                degraded_services.append(failure.target_component)

        return {
            "failure_type": failure.failure_type.value,
            "target": failure.target_component,
            "is_active": is_active,
            "latency_penalty_ms": latency_penalty_ms,
            "error_rate_pct": error_rate_pct,
            "degraded_services": degraded_services
        }
