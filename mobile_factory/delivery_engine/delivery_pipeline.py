"""
Delivery Pipeline (v1.0.0)
End-to-End Delivery Pipeline executing:
PRODUCT INTELLIGENCE -> PROJECT PLANNING -> SPRINT PLANNING -> ENGINEERING COUNCIL -> CODE GENERATION -> VERIFICATION -> RELEASE MANAGEMENT -> PRODUCTION CERTIFICATION
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence import ProductPipelineAdapter
from mobile_factory.delivery_engine.models import (
    ProjectPlan, Epic, FeatureTask, SprintPlan, TeamAssignment, RiskRecord, ReleasePlan, DeliveryReport
)
from mobile_factory.delivery_engine.project_planner import AutonomousProjectPlanner
from mobile_factory.delivery_engine.task_decomposition_engine import TaskDecompositionEngine
from mobile_factory.delivery_engine.sprint_planning_engine import SprintPlanningEngine
from mobile_factory.delivery_engine.estimation_engine import AIEstimationEngine
from mobile_factory.delivery_engine.resource_manager import AIResourceManager
from mobile_factory.delivery_engine.risk_engine import DeliveryRiskEngine
from mobile_factory.delivery_engine.progress_engine import ProjectProgressEngine
from mobile_factory.delivery_engine.release_manager import AutonomousReleaseManager
from mobile_factory.delivery_engine.report_builder import DeliveryReportBuilder


class DeliveryPipeline:
    """
    Master Delivery Pipeline Orchestrator.
    """

    def __init__(
        self,
        product_adapter: Optional[ProductPipelineAdapter] = None,
        project_planner: Optional[AutonomousProjectPlanner] = None,
        task_decomposer: Optional[TaskDecompositionEngine] = None,
        sprint_planner: Optional[SprintPlanningEngine] = None,
        estimator: Optional[AIEstimationEngine] = None,
        resource_manager: Optional[AIResourceManager] = None,
        risk_engine: Optional[DeliveryRiskEngine] = None,
        progress_engine: Optional[ProjectProgressEngine] = None,
        release_manager: Optional[AutonomousReleaseManager] = None,
        report_builder: Optional[DeliveryReportBuilder] = None
    ) -> None:
        self.product_adapter = product_adapter or ProductPipelineAdapter()
        self.project_planner = project_planner or AutonomousProjectPlanner()
        self.task_decomposer = task_decomposer or TaskDecompositionEngine()
        self.sprint_planner = sprint_planner or SprintPlanningEngine()
        self.estimator = estimator or AIEstimationEngine()
        self.resource_manager = resource_manager or AIResourceManager()
        self.risk_engine = risk_engine or DeliveryRiskEngine()
        self.progress_engine = progress_engine or ProjectProgressEngine()
        self.release_manager = release_manager or AutonomousReleaseManager()
        self.report_builder = report_builder or DeliveryReportBuilder()

    def execute_delivery(
        self,
        idea_prompt: str,
        project_name: str = "DeliveryApp",
        security_level: str = "HIGH"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end delivery pipeline:
        Product Intelligence -> Project Planning -> Sprint Planning -> Council -> Code Gen -> Verification -> Release Management -> Certification.

        Returns:
            Dict containing full delivery execution details and certified status.
        """
        # 1. Product Intelligence & Upstream Factory Execution
        prod_res = self.product_adapter.process_idea(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level
        )

        # 2. Autonomous Project Planning
        prd_analysis = prod_res["product_analysis"]
        feature_names = [f.feature_name for f in prd_analysis.prd.features]
        project_plan: ProjectPlan = self.project_planner.plan_project(
            project_name=project_name,
            vision_desc=prd_analysis.prd.vision.value_proposition,
            feature_names=feature_names
        )

        # 3. Task Decomposition & Estimation
        tasks: List[FeatureTask] = self.task_decomposer.decompose_epics(project_plan.epics, project_name)
        for t in tasks:
            est = self.estimator.estimate_task(t)
            t.estimate = est["development_effort"]

        # 4. Sprint Planning & Resource Allocation
        sprints: List[SprintPlan] = self.sprint_planner.plan_sprints(tasks)
        assignments: List[TeamAssignment] = self.resource_manager.assign_resources(tasks)

        # 5. Risk Analysis & Progress Tracking
        delivery_risks: List[RiskRecord] = self.risk_engine.analyze_risks(tasks)
        project_plan.risks.extend(delivery_risks)

        progress = self.progress_engine.track_progress(tasks, sprints)

        # 6. Autonomous Release Management
        release_plan: ReleasePlan = self.release_manager.prepare_release(
            project_name=project_name,
            tasks=tasks,
            version="1.0.0"
        )

        # 7. Delivery Report Compilation
        delivery_report = DeliveryReport(
            project_plan=project_plan,
            sprints=sprints,
            tasks=tasks,
            assignments=assignments,
            release_plan=release_plan,
            quality_passed=prod_res.get("certified", True)
        )

        report_md = self.report_builder.build_markdown_report(delivery_report, progress)
        certified = prod_res.get("certified", True) and delivery_report.quality_passed

        return {
            "project_name": project_name,
            "status": "SUCCESS" if certified else "BLOCKED",
            "certified": certified,
            "product_result": prod_res,
            "project_plan": project_plan,
            "sprints": sprints,
            "tasks": tasks,
            "assignments": assignments,
            "release_plan": release_plan,
            "progress": progress,
            "report_markdown": report_md
        }
