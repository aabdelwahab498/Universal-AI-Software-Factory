# tests/test_engineering_os.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.1 - Engineering Operating System (Engineering OS)."""

import sys
import asyncio
import tempfile
from pathlib import Path

# Add factory-engineering to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
engineering_dir = workspace_dir / "factory-engineering"

if str(engineering_dir) not in sys.path:
    sys.path.insert(0, str(engineering_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from engineering_os import (
    EngineeringOSKernel,
    EngineeringOrganizationRuntime,
    DepartmentRuntime,
    DepartmentType,
    AgentRuntime,
    AgentState,
    ResourceManager,
    ResourceLimits,
    WorkflowRuntime,
    WorkflowStep,
    StepType,
    EngineeringEconomy,
    CapabilityGraph,
    DependencyGraph,
    KnowledgeGraph,
    OrganizationSimulator,
    SprintEngine,
    EngineeringCommunicationSystem,
    MultiLevelReviewRuntime,
    ReviewStage,
    EngineeringMetrics,
    FounderCommandCenter,
    PluginRuntime,
    AssetMarketplace
)
from engineering_engine import EngineeringEngine


def test_agent_runtime_lifecycle():
    ar = AgentRuntime()
    agent = ar.create_agent("BackendDev-1", role="Backend Engineer", department="Backend", skills=["python", "rest"])
    assert agent.state == AgentState.READY
    assert agent.role == "Backend Engineer"

    # Work assignment
    assigned = ar.assign_work(agent.agent_id, {"id": "task-101", "name": "Build API"})
    assert assigned is True
    assert agent.state == AgentState.BUSY

    # Completion
    completed = ar.complete_work(agent.agent_id, {"status": "success"}, cost=0.15)
    assert completed is True
    assert agent.state == AgentState.IDLE
    assert agent.budget_spent == 0.15


def test_department_runtime():
    dr = DepartmentRuntime()
    depts = dr.list_departments()
    assert len(depts) == 12

    qa_dept = dr.get_department("QA")
    assert qa_dept is not None
    assert qa_dept.name == "QA"

    # Custom department extension
    custom_dept = dr.register_custom_department("QuantumResearch")
    assert custom_dept.name == "QuantumResearch"


def test_organization_runtime():
    orun = EngineeringOrganizationRuntime()
    org = orun.create_organization("Mishkat-Org", project_id="proj-123")
    assert org.status == "INITIALIZED"

    plan = [
        {"role": "Backend Engineer", "department": "Backend", "count": 2, "skills": ["python", "fastapi"]},
        {"role": "QA Engineer", "department": "QA", "count": 1, "skills": ["pytest"]}
    ]
    hired = orun.hire_virtual_workforce(org.org_id, plan)
    assert len(hired) == 3
    assert org.status == "ACTIVE"

    health = orun.get_health_status(org.org_id)
    assert health["total_agents"] == 3


def test_resource_manager():
    limits = ResourceLimits(max_parallelism=2, max_ai_cost_usd=10.0)
    rm = ResourceManager(limits)

    assert rm.can_allocate() is True
    assert rm.allocate_task("task-1") is True
    assert rm.allocate_task("task-2") is True
    assert rm.can_allocate() is False  # Max parallelism reached

    rm.release_task("task-1", tokens_used=5000, actual_cost=0.50)
    assert rm.can_allocate() is True
    assert rm.get_total_cost() == 0.50


def test_workflow_runtime():
    wf_rt = WorkflowRuntime()
    results = []

    def action_step1(ctx):
        results.append("step1")
        return {"step1_done": True}

    def action_step2(ctx):
        results.append("step2")
        return {"step2_done": True}

    s1 = WorkflowStep(step_id="s1", name="Step 1", action=action_step1)
    s2 = WorkflowStep(step_id="s2", name="Step 2", action=action_step2)

    wf = wf_rt.create_workflow("TestWorkflow", steps=[s1, s2])
    res = asyncio.run(wf_rt.execute_workflow(wf.workflow_id))

    assert results == ["step1", "step2"]
    assert res["step1_done"] is True
    assert res["step2_done"] is True


def test_engineering_economy():
    econ = EngineeringEconomy(human_hourly_rate=120.0)
    report = econ.calculate_cost_report(tokens_used=1_000_000, execution_seconds=3600.0, estimated_human_hours=20.0)

    assert report.total_ai_cost > 0
    assert report.estimated_human_cost == 2400.0
    assert report.estimated_savings > 0
    assert report.roi_percent > 100.0


def test_capability_graph():
    cg = CapabilityGraph()
    cg.register_agent_skills("agent-1", ["backend-engineer", "rest-api", "jwt"])
    cg.register_agent_skills("agent-2", ["frontend-engineer", "react"])

    matches = cg.find_matching_agents(["jwt", "rest-api"])
    assert len(matches) > 0
    assert matches[0]["agent_id"] == "agent-1"


def test_dependency_graph():
    dg = DependencyGraph()
    dg.add_node("proj-1", "Project", "Mishkat Platform")
    dg.add_node("epic-1", "Epic", "Core API")
    dg.add_node("task-1", "Task", "Database Migration")

    dg.add_dependency("proj-1", "epic-1")
    dg.add_dependency("epic-1", "task-1")

    impact = dg.analyze_impact("task-1")
    assert impact["impact_count"] == 2
    assert "Mishkat Platform" in impact["impacted_names"]


def test_knowledge_graph():
    kg = KnowledgeGraph()
    n1 = kg.add_node("Architectures", "Clean Architecture", {"pattern": "Domain Driven"}, tags=["architecture", "ddd"])
    n2 = kg.add_node("Technologies", "PostgreSQL", {"type": "RDBMS"}, tags=["database", "sql"])

    kg.add_relation(n1.node_id, n2.node_id, "Uses")

    search_res = kg.search_knowledge("architecture")
    assert len(search_res) == 1
    assert search_res[0].title == "Clean Architecture"

    related = kg.get_related(n1.node_id)
    assert len(related) == 1
    assert related[0]["relation"] == "Uses"


def test_organization_simulator():
    sim = OrganizationSimulator()
    report = sim.simulate("Mishkat", "AI Learning platform", complexity_rating="MEDIUM")

    assert "best" in report.scenarios
    assert "expected" in report.scenarios
    assert "worst" in report.scenarios
    assert len(report.recommended_hiring) > 0


def test_sprint_engine():
    se = SprintEngine()
    item1 = se.create_backlog_item("Setup DB Schema", item_type="Task", story_points=5)
    sprint = se.create_sprint("Sprint 1")

    se.add_to_sprint(sprint.sprint_id, item1.item_id)
    se.start_sprint(sprint.sprint_id)

    completed = se.complete_item(sprint.sprint_id, item1.item_id)
    assert completed is True

    summary = se.finish_sprint(sprint.sprint_id, ["Great velocity!"])
    assert summary["completed_points"] == 5
    assert summary["velocity"] == 5


def test_communication_system():
    cs = EngineeringCommunicationSystem()
    thread = cs.create_thread("Architecture Sync")
    msg = cs.post_message(thread.thread_id, "cto-1", "CTO", "Please review PRD", msg_type="DECISION", mentions=["arch-1"])

    assert msg is not None
    inbox = cs.get_inbox_for_agent("arch-1")
    assert len(inbox) == 1


def test_multi_level_review_runtime():
    mr = MultiLevelReviewRuntime()
    tasks = mr.initiate_review_pipeline("art-99")
    assert len(tasks) == 5

    for t in tasks:
        mr.submit_review("art-99", t.stage, "reviewer-1", approved=True, comments="LGTM")

    status = mr.get_review_status("art-99")
    assert status["is_release_ready"] is True


def test_engineering_os_kernel_and_engine():
    kernel = EngineeringOSKernel()
    kernel.boot()

    res = kernel.simulate_and_create_organization(
        project_name="Mishkat",
        business_idea="AI Quran learning app",
        project_id="proj-999",
        complexity="MEDIUM"
    )
    assert res["status"] == "ENGINEERING_OS_ACTIVE"
    assert res["hired_workforce_count"] > 0

    console = kernel.get_founder_console("proj-999")
    assert console["company_status"] == "OPERATIONAL"

    # Test facade integration in EngineeringEngine
    engine = EngineeringEngine()
    prod = engine.create_product("Mishkat", "AI Quran learning app")
    assert prod["state"] == "INITIALIZED"
    assert prod["hired_workforce_count"] > 0

    console_over = engine.get_founder_console()
    assert console_over["company_status"] == "OPERATIONAL"
