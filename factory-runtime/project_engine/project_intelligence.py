import time
from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    ProjectCreated,
    RequirementsAnalyzed,
    ArchitectureGenerated,
    SpecificationCompleted,
    PipelineCreated,
    MilestoneCompleted,
    ReleasePrepared
)

from orchestrator.orchestrator import RuntimeOrchestrator
from execution.execution_engine import RuntimeExecutionEngine
from agent_runtime.agent_manager import AgentManager
from knowledge.knowledge_engine import KnowledgeEngine
from collaboration.collaboration_engine import CollaborationEngine
from plugins.plugin_manager import PluginManager

from .project_state import ProjectState
from .project_registry import ProjectRegistry, ProjectMetadata
from .project_context import ProjectContextEngine
from .requirement_analyzer import RequirementAnalyzer, RequirementAnalysisReport
from .specification_engine import SpecificationEngine, SoftwareSpecificationSet
from .architecture_generator import ArchitectureGenerator, ArchitectureBlueprint
from .technology_selector import TechnologySelector
from .database_designer import DatabaseDesigner, DatabaseSchema
from .api_designer import APIDesigner, APISpecification
from .frontend_planner import FrontendPlanner, FrontendPlan
from .security_planner import SecurityPlanner, SecurityPlan
from .testing_planner import TestingPlanner, TestingPlan
from .deployment_planner import DeploymentPlanner, DeploymentPlan
from .artifact_manager import ArtifactManager, ProjectArtifact
from .milestone_manager import MilestoneManager, Milestone
from .release_manager import ReleaseManager, ReleasePackage
from .project_manager import ProjectManager

class ProjectIntelligence:
    """
    Master Gateway & Facade for the Project Intelligence & Software Factory Pipeline Engine (Runtime v0.10.0).
    Orchestrates projects end-to-end from requirement analysis to DAG pipeline conversion, execution monitoring,
    and release preparation across Orchestrator, ExecutionEngine, KnowledgeEngine, CollaborationEngine, and PluginManager.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None,
        orchestrator: Optional[RuntimeOrchestrator] = None,
        execution_engine: Optional[RuntimeExecutionEngine] = None,
        agent_manager: Optional[AgentManager] = None,
        knowledge_engine: Optional[KnowledgeEngine] = None,
        collaboration_engine: Optional[CollaborationEngine] = None,
        plugin_manager: Optional[PluginManager] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.orchestrator = orchestrator or RuntimeOrchestrator(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.execution_engine = execution_engine or RuntimeExecutionEngine(event_bus=self.event_bus)
        self.agent_manager = agent_manager or AgentManager(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.knowledge_engine = knowledge_engine or KnowledgeEngine(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.collaboration_engine = collaboration_engine or CollaborationEngine(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.plugin_manager = plugin_manager or PluginManager(event_bus=self.event_bus, workspace_root=self.workspace_root)

        self.project_manager = ProjectManager(workspace_root=self.workspace_root)
        self.context_engine = ProjectContextEngine(knowledge_engine=self.knowledge_engine)
        self.requirement_analyzer = RequirementAnalyzer()
        from .prompt_intent_translator import PromptIntentTranslator, ProjectIntentResult
        self.intent_translator = PromptIntentTranslator(analyzer=self.requirement_analyzer)
        self.specification_engine = SpecificationEngine()
        self.technology_selector = TechnologySelector()
        self.architecture_generator = ArchitectureGenerator(tech_selector=self.technology_selector)
        self.database_designer = DatabaseDesigner()
        self.api_designer = APIDesigner()
        self.frontend_planner = FrontendPlanner()
        self.security_planner = SecurityPlanner()
        self.testing_planner = TestingPlanner()
        self.deployment_planner = DeploymentPlanner()
        self.artifact_manager = ArtifactManager()
        self.milestone_manager = MilestoneManager()
        self.release_manager = ReleaseManager()

    def create_factory_project(self, name: str, domain_type: str = "web_enterprise") -> ProjectMetadata:
        meta = self.project_manager.create_project(name, domain_type)
        self.event_bus.publish_sync(ProjectCreated(payload={"project_id": meta.project_id, "name": name}))
        return meta

    def create_spec_from_brief(
        self,
        user_prompt: str,
        project_name: Optional[str] = None
    ):
        """
        Translates natural-language business project brief into a validated FullStackProjectSpecification.
        """
        return self.intent_translator.translate_brief(user_prompt, project_name=project_name)

    def analyze_and_plan_project(
        self,
        project_id: str,
        user_prompt: str
    ) -> Dict[str, Any]:
        meta = self.project_manager.registry.get_project(project_id)
        if not meta:
            raise ValueError(f"Project '{project_id}' not found")

        # 1. Update State -> ANALYZING
        self.project_manager.registry.update_state(project_id, ProjectState.ANALYZING)
        req_report = self.requirement_analyzer.analyze_requirements(user_prompt, project_name=meta.name)
        self.context_engine.set_requirements(req_report.__dict__)
        self.event_bus.publish_sync(RequirementsAnalyzed(payload={"project_id": project_id}))

        # 2. Update State -> PLANNING & Generate Specs
        self.project_manager.registry.update_state(project_id, ProjectState.PLANNING)
        spec_set = self.specification_engine.generate_specifications(req_report)
        self.context_engine.add_specification("PRD", {"content": spec_set.prd})
        self.context_engine.add_specification("SRS", {"content": spec_set.srs})
        self.event_bus.publish_sync(SpecificationCompleted(payload={"project_id": project_id}))

        # 3. Update State -> ARCHITECTING & Generate Blueprint
        self.project_manager.registry.update_state(project_id, ProjectState.ARCHITECTING)
        arch_blueprint = self.architecture_generator.generate_architecture(system_name=meta.name)
        db_schema = self.database_designer.design_database()
        api_spec = self.api_designer.design_api(title=meta.name)

        self.context_engine.set_architecture(arch_blueprint.__dict__)
        self.event_bus.publish_sync(ArchitectureGenerated(payload={"project_id": project_id}))

        # Store artifacts
        self.artifact_manager.create_artifact("PRD.md", "document", spec_set.prd)
        self.artifact_manager.create_artifact("Architecture.md", "document", spec_set.technical_spec)
        self.artifact_manager.create_artifact("schema.sql", "db_schema", "\n".join(db_schema.migrations))

        updated_project = self.project_manager.registry.get_project(project_id)
        current_state = (updated_project.state if updated_project else meta.state).value

        return {
            "project_id": project_id,
            "state": current_state,
            "requirements": req_report,
            "specifications": spec_set,
            "architecture": arch_blueprint,
            "database_schema": db_schema,
            "api_specification": api_spec
        }

    def build_execution_pipeline(self, project_id: str) -> Dict[str, Any]:
        """
        Converts the project software engineering lifecycle into an actionable workflow DAG pipeline.
        """
        meta = self.project_manager.registry.get_project(project_id)
        if not meta:
            raise ValueError(f"Project '{project_id}' not found")

        self.project_manager.registry.update_state(project_id, ProjectState.BUILDING)

        milestone = self.milestone_manager.create_milestone("Core MVP Pipeline Milestone")
        t1 = self.milestone_manager.add_task(milestone.milestone_id, "Architecture & Contract Design")
        t2 = self.milestone_manager.add_task(milestone.milestone_id, "Database Migration & Models", dependencies=[t1.task_id])
        t3 = self.milestone_manager.add_task(milestone.milestone_id, "Backend API Implementation", dependencies=[t2.task_id])
        t4 = self.milestone_manager.add_task(milestone.milestone_id, "Frontend UI Implementation", dependencies=[t1.task_id])
        t5 = self.milestone_manager.add_task(milestone.milestone_id, "QA & Integration Testing", dependencies=[t3.task_id, t4.task_id])

        self.event_bus.publish_sync(PipelineCreated(payload={"project_id": project_id, "milestone_id": milestone.milestone_id}))

        return {
            "project_id": project_id,
            "milestone": milestone,
            "task_count": len(milestone.tasks)
        }

    def prepare_project_release(self, project_id: str, version: str = "1.0.0") -> ReleasePackage:
        self.project_manager.registry.update_state(project_id, ProjectState.RELEASING)
        rel_pkg = self.release_manager.prepare_release(
            project_id=project_id,
            version=version,
            features_added=["User Auth API", "Dashboard Web App", "PostgreSQL Storage"],
            bug_fixes=["Resolved CORS headers"]
        )
        self.project_manager.registry.update_state(project_id, ProjectState.DEPLOYED)
        self.event_bus.publish_sync(ReleasePrepared(payload={"project_id": project_id, "version": version}))
        return rel_pkg
