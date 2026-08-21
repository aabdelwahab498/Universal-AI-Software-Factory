"""
Prediction Engine (v1.0.0)
Synthesizes predictive forecasts for the DigitalTwin across:
Future Timeline, Risk Forecast, Performance Forecast, Cost Forecast, Delivery Forecast,
Quality Forecast, and Security Forecast.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.digital_twin.models import (
    DigitalTwin, SimulationScenario, ArchitectureSimulation, EconomicSimulation, SimulationPrediction
)


class PredictionEngine:
    """
    Synthesizes discrete simulation metrics into high-level strategic forecasts.
    """

    def predict_future(
        self,
        twin: DigitalTwin,
        arch_sim: ArchitectureSimulation,
        econ_sim: EconomicSimulation,
        scenario: SimulationScenario,
        project_sim_res: Dict[str, Any]
    ) -> SimulationPrediction:
        """
        Calculates holistic predictions for future project trajectory.
        """
        timeline_days = int(project_sim_res.get("simulated_weeks", 4.0) * 7)
        
        # Risk forecast assessment
        if arch_sim.failure_propagation_score > 0.3 or econ_sim.roi_percentage < 0:
            risk_forecast = "HIGH_RISK"
        elif arch_sim.database_contention_index > 0.2:
            risk_forecast = "MODERATE_RISK"
        else:
            risk_forecast = "LOW_RISK"

        # Performance forecast
        if arch_sim.latency_p99_ms < 100.0:
            perf_forecast = "HIGH_PERFORMANCE"
        elif arch_sim.latency_p99_ms < 300.0:
            perf_forecast = "ACCEPTABLE_PERFORMANCE"
        else:
            perf_forecast = "DEGRADED_PERFORMANCE"

        # Cost forecast (3-month projection)
        cloud_cost_forecast = round(econ_sim.burn_rate * 3.0, 2)
        delivery_weeks = round(project_sim_res.get("simulated_weeks", 4.0), 1)

        # Quality & Security Scores
        quality_score = round(max(0.70, 0.98 - (arch_sim.failure_propagation_score * 0.5)), 2)
        security_score = 0.98 if twin.security_level == "HIGH" else 0.88

        key_findings = [
            f"Projected delivery completion in {delivery_weeks} weeks ({timeline_days} days).",
            f"Architecture stability rating: {perf_forecast} (P99 Latency: {arch_sim.latency_p99_ms} ms).",
            f"Financial trajectory: 3-month operational cost ${cloud_cost_forecast} USD.",
            f"Overall risk classification: {risk_forecast}."
        ]

        return SimulationPrediction(
            future_timeline_days=timeline_days,
            risk_forecast=risk_forecast,
            performance_forecast=perf_forecast,
            cost_forecast_usd=cloud_cost_forecast,
            delivery_forecast_weeks=delivery_weeks,
            quality_forecast_score=quality_score,
            security_forecast_score=security_score,
            key_findings=key_findings
        )
