import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Add workspace root and factory-runtime to path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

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

from project_engine.project_state import ProjectState, ProjectStateValidator
from project_engine.project_registry import ProjectRegistry, ProjectMetadata
from project_engine.project_context import ProjectContextEngine
from project_engine.requirement_analyzer import RequirementAnalyzer
from project_engine.specification_engine import SpecificationEngine
from project_engine.technology_selector import TechnologySelector
from project_engine.architecture_generator import ArchitectureGenerator
from project_engine.database_designer import DatabaseDesigner
from project_engine.api_designer import APIDesigner
from project_engine.frontend_planner import FrontendPlanner
from project_engine.security_planner import SecurityPlanner
from project_engine.testing_planner import TestingPlanner
from project_engine.deployment_planner import DeploymentPlanner
from project_engine.artifact_manager import ArtifactManager
from project_engine.milestone_manager import MilestoneManager
from project_engine.release_manager import ReleaseManager
from project_engine.project_manager import ProjectManager
from project_engine.project_intelligence import ProjectIntelligence

class TestProjectEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_project_state_transitions(self):
        self.assertTrue(ProjectStateValidator.can_transition(ProjectState.CREATED, ProjectState.ANALYZING))
        self.assertTrue(ProjectStateValidator.can_transition(ProjectState.ANALYZING, ProjectState.PLANNING))
        self.assertFalse(ProjectStateValidator.can_transition(ProjectState.CREATED, ProjectState.DEPLOYED))

    def test_project_registry_registration(self):
        reg = ProjectRegistry()
        meta = reg.register_project("Test SaaS App")
        self.assertEqual(meta.name, "Test SaaS App")
        self.assertEqual(meta.state, ProjectState.CREATED)

        updated = reg.update_state(meta.project_id, ProjectState.ANALYZING)
        self.assertTrue(updated)
        self.assertEqual(meta.state, ProjectState.ANALYZING)

    def test_project_registry_list(self):
        reg = ProjectRegistry()
        reg.register_project("P1")
        reg.register_project("P2")
        self.assertEqual(len(list(reg.list_projects())), 2)

    def test_project_context_engine_integration(self):
        ctx = ProjectContextEngine()
        ctx.set_requirements({"scope": "e-commerce"})
        ctx.record_decision("d1", "planning", "DB Choice", "Selected Postgres")

        full_ctx = ctx.get_full_context()
        self.assertEqual(full_ctx["requirements"]["scope"], "e-commerce")
        self.assertEqual(len(full_ctx["decisions"]), 1)

    def test_requirement_analyzer_processing(self):
        ra = RequirementAnalyzer()
        report = ra.analyze_requirements("Build an enterprise SaaS platform with microservices", project_name="SaaS Pro")

        self.assertEqual(report.project_name, "SaaS Pro")
        self.assertEqual(report.complexity_estimation, "ENTERPRISE")
        self.assertTrue(len(report.functional_requirements) >= 2)
        self.assertTrue(len(report.user_stories) >= 2)

    def test_requirement_analyzer_complexity(self):
        ra = RequirementAnalyzer()
        rep_low = ra.analyze_requirements("Create a simple landing page MVP")
        self.assertEqual(rep_low.complexity_estimation, "LOW")

    def test_specification_engine_generation(self):
        ra = RequirementAnalyzer()
        report = ra.analyze_requirements("Build web portal")

        se = SpecificationEngine()
        specs = se.generate_specifications(report)

        self.assertIn("Product Requirement Document", specs.prd)
        self.assertIn("Software Requirement Specification", specs.srs)
        self.assertIn("Technical Specification", specs.technical_spec)
        self.assertIn("API Specification", specs.api_spec)

    def test_technology_selector_evaluation_web(self):
        ts = TechnologySelector()
        stack = ts.select_technology_stack(domain_type="web_enterprise")
        self.assertEqual(stack.frontend, "React")
        self.assertEqual(stack.database, "PostgreSQL")

    def test_technology_selector_evaluation_mobile(self):
        ts = TechnologySelector()
        stack = ts.select_technology_stack(domain_type="mobile")
        self.assertEqual(stack.frontend, "Flutter")

    def test_technology_selector_evaluation_data_ai(self):
        ts = TechnologySelector()
        stack = ts.select_technology_stack(domain_type="data_ai")
        self.assertIn("Python", stack.backend)

    def test_technology_selector_dotnet(self):
        ts = TechnologySelector()
        stack = ts.select_technology_stack(domain_type="enterprise_dotnet")
        self.assertIn(".NET", stack.backend)
        self.assertEqual(stack.database, "SQL Server")

    def test_architecture_generator_creation(self):
        ag = ArchitectureGenerator()
        arch = ag.generate_architecture("Payment System")

        self.assertEqual(arch.system_name, "Payment System")
        self.assertEqual(arch.pattern, "Modular Monolith")
        self.assertTrue(len(arch.service_boundaries) >= 3)

    def test_database_designer_schema(self):
        dbd = DatabaseDesigner()
        schema = dbd.design_database("PostgreSQL")

        self.assertEqual(schema.database_engine, "PostgreSQL")
        self.assertEqual(len(schema.tables), 2)
        self.assertEqual(schema.tables[0].name, "users")

    def test_api_designer_endpoints(self):
        ad = APIDesigner()
        api = ad.design_api("Shop API")

        self.assertEqual(api.title, "Shop API")
        self.assertTrue(len(api.endpoints) >= 3)
        self.assertEqual(api.endpoints[0].method, "POST")

    def test_frontend_planner_components(self):
        fp = FrontendPlanner()
        plan = fp.plan_frontend("React")

        self.assertEqual(plan.framework, "React")
        self.assertIn("LoginScreen", plan.screens)
        self.assertTrue(len(plan.components) >= 3)

    def test_security_planner_policies(self):
        sp = SecurityPlanner()
        sec = sp.plan_security()

        self.assertIn("OAuth2", sec.auth_mechanism)
        self.assertIn("Admin", sec.rbac_roles)

    def test_testing_planner_suites(self):
        tp = TestingPlanner()
        plan = tp.plan_testing()

        self.assertEqual(plan.coverage_target, 85.0)
        self.assertTrue(len(plan.quality_gates) >= 3)

    def test_deployment_planner_manifests(self):
        dp = DeploymentPlanner()
        plan = dp.plan_deployment("GCP Cloud Run")

        self.assertEqual(plan.target_environment, "GCP Cloud Run")
        self.assertTrue(len(plan.cicd_pipeline) >= 5)

    def test_artifact_manager_create_and_update(self):
        am = ArtifactManager()
        art = am.create_artifact("schema.sql", "db_schema", "CREATE TABLE t1;")

        self.assertEqual(art.version, 1)
        updated = am.update_artifact(art.artifact_id, "CREATE TABLE t1; CREATE TABLE t2;")
        self.assertIsNotNone(updated)
        assert updated is not None

        self.assertEqual(updated.version, 2)
        self.assertEqual(len(updated.history), 2)

    def test_artifact_manager_rollback(self):
        am = ArtifactManager()
        art = am.create_artifact("config.yaml", "document", "v1 content")
        am.update_artifact(art.artifact_id, "v2 content")

        rb = am.rollback_artifact(art.artifact_id, target_version=1)
        self.assertIsNotNone(rb)
        assert rb is not None
        self.assertEqual(rb.content, "v1 content")

    def test_milestone_manager_epics_tasks(self):
        mm = MilestoneManager()
        ms = mm.create_milestone("Sprint 1")
        t1 = mm.add_task(ms.milestone_id, "Setup Repo")

        self.assertEqual(t1.title, "Setup Repo")
        self.assertEqual(len(ms.tasks), 1)

    def test_milestone_manager_progress(self):
        mm = MilestoneManager()
        ms = mm.create_milestone("Sprint 1")
        t1 = mm.add_task(ms.milestone_id, "T1")
        t2 = mm.add_task(ms.milestone_id, "T2")

        self.assertEqual(mm.get_progress(ms.milestone_id), 0.0)
        mm.update_task_status(ms.milestone_id, t1.task_id, "COMPLETED")
        self.assertEqual(mm.get_progress(ms.milestone_id), 50.0)

    def test_milestone_manager_quality_gates(self):
        mm = MilestoneManager()
        ms = mm.create_milestone("Sprint 1")
        t1 = mm.add_task(ms.milestone_id, "T1")
        mm.update_task_status(ms.milestone_id, t1.task_id, "COMPLETED")

        self.assertTrue(ms.quality_gates_passed)

    def test_release_manager_preparation(self):
        rm = ReleaseManager()
        rel = rm.prepare_release("prj_1", "1.0.0", ["Auth API"], ["Fix CORS"])

        self.assertEqual(rel.version, "1.0.0")
        self.assertIn("Auth API", rel.changelog)
        self.assertTrue(len(rel.deployment_checklist) >= 4)

    def test_project_manager_creation(self):
        pm = ProjectManager(workspace_root=self.temp_workspace)
        meta = pm.create_project("E-Commerce Portal")

        self.assertEqual(meta.name, "E-Commerce Portal")
        prj_dir = pm.get_project_dir(meta.project_id)
        self.assertTrue(prj_dir.exists())

    def test_project_intelligence_create_project(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)
        meta = pi.create_factory_project("FinTech Engine")
        self.assertEqual(meta.name, "FinTech Engine")

    def test_project_intelligence_analyze_and_plan(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)
        meta = pi.create_factory_project("Health Portal")

        result = pi.analyze_and_plan_project(meta.project_id, "Build a secure patient portal with medical history")
        self.assertEqual(result["project_id"], meta.project_id)
        self.assertEqual(result["state"], ProjectState.ARCHITECTING.value)
        self.assertIsNotNone(result["architecture"])

    def test_project_intelligence_build_pipeline(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)
        meta = pi.create_factory_project("IoT Gateway")

        res = pi.build_execution_pipeline(meta.project_id)
        self.assertEqual(res["task_count"], 5)

    def test_project_intelligence_release(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)
        meta = pi.create_factory_project("AI Analytics Platform")

        rel = pi.prepare_project_release(meta.project_id, "1.0.0")
        self.assertEqual(rel.version, "1.0.0")

    def test_event_bus_project_notifications(self):
        bus = EventBus()
        events = []

        def handler(evt):
            events.append(evt)

        bus.subscribe(ProjectCreated, handler)

        pi = ProjectIntelligence(event_bus=bus, workspace_root=self.temp_workspace)
        pi.create_factory_project("Notified App")

        self.assertEqual(len(events), 1)

    def test_full_project_engine_pipeline(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)

        # 1. Create project
        meta = pi.create_factory_project("Enterprise ERP Engine")

        # 2. Analyze requirements & architect
        plan_res = pi.analyze_and_plan_project(meta.project_id, "Build an enterprise ERP with module microservices")
        self.assertIsNotNone(plan_res["requirements"])

        # 3. Build execution pipeline
        pipe_res = pi.build_execution_pipeline(meta.project_id)
        self.assertEqual(pipe_res["task_count"], 5)

        # 4. Prepare production release
        rel_pkg = pi.prepare_project_release(meta.project_id, "1.0.0")
        self.assertEqual(rel_pkg.version, "1.0.0")

    def test_backward_compatibility(self):
        pi = ProjectIntelligence(workspace_root=self.temp_workspace)
        self.assertIsNotNone(pi.orchestrator)
        self.assertIsNotNone(pi.execution_engine)

if __name__ == "__main__":
    unittest.main()
