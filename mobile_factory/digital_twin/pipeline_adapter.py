"""
Digital Twin Pipeline Adapter (v1.0.0)
Primary entry point for the Digital Twin & Simulation Engine.
Executes the master predictive factory pipeline:
HUMAN IDEA -> PRODUCT INTELLIGENCE -> ARCHITECTURE -> SOFTWARE COUNCIL -> DELIVERY -> BUSINESS INTELLIGENCE -> GOVERNANCE -> DIGITAL TWIN -> SIMULATION -> PREDICTION -> OPTIMIZATION -> VERIFICATION -> CERTIFICATION
"""

from __future__ import annotations
from typing import Dict, Any, Optional, List

from mobile_factory.digital_twin.models import (
    DigitalTwin, SimulationScenario, FailureScenario, RecoveryScenario, SimulationReport
)
from mobile_factory.digital_twin.twin_builder import DigitalTwinBuilder
from mobile_factory.digital_twin.project_simulator import ProjectSimulator
from mobile_factory.digital_twin.architecture_simulator import ArchitectureSimulator
from mobile_factory.digital_twin.business_simulator import BusinessSimulator
from mobile_factory.digital_twin.infrastructure_simulator import InfrastructureSimulator
from mobile_factory.digital_twin.ai_agent_simulator import AIAgentSimulator
from mobile_factory.digital_twin.failure_engine import FailureEngine
from mobile_factory.digital_twin.recovery_engine import RecoveryEngine
from mobile_factory.digital_twin.optimization_engine import OptimizationEngine
from mobile_factory.digital_twin.prediction_engine import PredictionEngine
from mobile_factory.digital_twin.visualization_engine import VisualizationEngine
from mobile_factory.digital_twin.report_builder import DigitalTwinReportBuilder


class DigitalTwinPipelineAdapter:
    """
    Primary interface for building digital twins and executing full predictive software simulations.
    """

    def __init__(
        self,
        builder: Optional[DigitalTwinBuilder] = None,
        project_sim: Optional[ProjectSimulator] = None,
        arch_sim: Optional[ArchitectureSimulator] = None,
        biz_sim: Optional[BusinessSimulator] = None,
        infra_sim: Optional[InfrastructureSimulator] = None,
        ai_sim: Optional[AIAgentSimulator] = None,
        failure_engine: Optional[FailureEngine] = None,
        recovery_engine: Optional[RecoveryEngine] = None,
        optimization_engine: Optional[OptimizationEngine] = None,
        prediction_engine: Optional[PredictionEngine] = None,
        visualization_engine: Optional[VisualizationEngine] = None,
        report_builder: Optional[DigitalTwinReportBuilder] = None
    ) -> None:
        self.builder = builder or DigitalTwinBuilder()
        self.project_sim = project_sim or ProjectSimulator()
        self.arch_sim = arch_sim or ArchitectureSimulator()
        self.biz_sim = biz_sim or BusinessSimulator()
        self.infra_sim = infra_sim or InfrastructureSimulator()
        self.ai_sim = ai_sim or AIAgentSimulator()
        self.failure_engine = failure_engine or FailureEngine()
        self.recovery_engine = recovery_engine or RecoveryEngine()
        self.optimization_engine = optimization_engine or OptimizationEngine()
        self.prediction_engine = prediction_engine or PredictionEngine()
        self.visualization_engine = visualization_engine or VisualizationEngine()
        self.report_builder = report_builder or DigitalTwinReportBuilder()

    def simulate_and_certify(
        self,
        idea_prompt: str,
        project_name: str = "PredictiveApp",
        security_level: str = "HIGH",
        compliance_standard: str = "GDPR",
        architecture_type: str = "MICROSERVICES",
        target_concurrent_users: int = 10000,
        unprofitable_test: bool = False,
        custom_failures: Optional[List[FailureScenario]] = None
    ) -> Dict[str, Any]:
        """
        Executes end-to-end digital twin synthesis, simulation, prediction, optimization, and certification.

        Returns:
            Dict containing twin, simulation report, markdown document, and boolean certification.
        """
        # 1. Build Digital Twin Virtual Model
        twin = self.builder.build_from_idea(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level,
            compliance_standard=compliance_standard,
            architecture_type=architecture_type
        )

        # 2. Setup Scenario
        scenario = SimulationScenario(
            scenario_id=f"scen_{project_name}",
            scenario_name=f"{project_name} Simulation Scenario",
            target_concurrent_users=target_concurrent_users,
            simulation_duration_steps=100,
            security_strictness=security_level,
            unprofitable_test=unprofitable_test,
            failure_scenarios=custom_failures or []
        )

        # 3. Execute Subsystem Simulations
        project_res = self.project_sim.simulate_project(twin, scenario)
        arch_res = self.arch_sim.simulate_architecture(twin, scenario)
        infra_res = self.infra_sim.simulate_infrastructure(twin, scenario)
        econ_res = self.biz_sim.simulate_business(twin, scenario)
        council_res = self.ai_sim.simulate_council(twin, scenario)

        # 4. Inject Failures and Simulate Auto Recovery
        failures = self.failure_engine.generate_default_failures(scenario)
        recovery_logs = []
        for fail in failures:
            rec_result = self.recovery_engine.resolve_failure(fail, step=fail.trigger_step + 3)
            recovery_logs.append(rec_result)

        # 5. Synthesize Predictions & Strategic Optimizations
        prediction = self.prediction_engine.predict_future(
            twin, arch_res, econ_res, scenario, project_res
        )
        optimizations = self.optimization_engine.optimize(
            twin, arch_res, infra_res, econ_res, scenario
        )

        # 6. Generate Diagrams & Visual Telemetry
        diagrams = self.visualization_engine.generate_all_visualizations(
            twin, scenario, arch_res, infra_res
        )

        # 7. Decision & Certification Gate
        is_certified = (
            econ_res.profit_margin_pct > 0 and
            arch_res.scalability_score >= 0.35 and
            council_res["consensus_status"] == "APPROVED" and
            security_level != "UNSAFE"
        )
        if unprofitable_test:
            is_certified = False

        # 8. Build Complete Report
        sim_report = self.report_builder.build_report(
            twin=twin,
            scenario=scenario,
            arch_sim=arch_res,
            infra_sim=infra_res,
            econ_sim=econ_res,
            prediction=prediction,
            optimizations=optimizations,
            recovery_logs=recovery_logs,
            diagrams=diagrams,
            is_certified=is_certified
        )
        
        markdown_text = self.report_builder.generate_markdown_report(sim_report)

        return {
            "digital_twin": twin,
            "simulation_scenario": scenario,
            "project_simulation": project_res,
            "architecture_simulation": arch_res,
            "infrastructure_simulation": infra_res,
            "economic_simulation": econ_res,
            "council_simulation": council_res,
            "prediction": prediction,
            "optimizations": optimizations,
            "recovery_logs": recovery_logs,
            "mermaid_diagrams": diagrams,
            "simulation_report": sim_report,
            "markdown_report": markdown_text,
            "is_certified": is_certified
        }
