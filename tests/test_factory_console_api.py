# tests/test_factory_console_api.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.21.0 - Factory Control Plane REST APIs."""

import sys
import os
import unittest
import tempfile
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from api.app import (
    health_check,
    get_dashboard_summary,
    list_projects,
    create_project,
    execute_project,
    list_executions,
    list_agents,
    list_approvals,
    decide_approval,
    query_memory,
    get_quality_reports,
    get_security_logs,
    list_admin_users
)
from api.schemas import ProjectCreateSchema, ApprovalDecisionSchema


class TestFactoryConsoleAPI(unittest.TestCase):

    def test_health_check(self):
        res = health_check()
        self.assertEqual(res["status"], "healthy")
        self.assertEqual(res["version"], "0.21.0")

    def test_get_dashboard_summary(self):
        summary = get_dashboard_summary()
        self.assertIn("total_projects", summary)
        self.assertIn("total_agent_roles", summary)
        self.assertIn("system_status", summary)
        self.assertEqual(summary["system_status"], "OPERATIONAL")

    def test_project_management_endpoints(self):
        # Create Project
        schema = ProjectCreateSchema(
            project_id="proj-api-test",
            name="API Test Project",
            description="Testing Control Plane APIs",
            requirements="FastAPI endpoint tests"
        )
        res = create_project(schema)
        self.assertEqual(res["project_id"], "proj-api-test")
        self.assertEqual(res["status"], "CREATED")

        # List Projects
        projects = list_projects()
        self.assertGreater(len(projects), 0)

    def test_list_agents(self):
        agents = list_agents()
        self.assertEqual(len(agents), 6)
        roles = [a["role_name"] for a in agents]
        self.assertIn("product_analyst", roles)
        self.assertIn("solution_architect", roles)
        self.assertIn("backend_engineer", roles)

    def test_approval_endpoints(self):
        # Create gate manually via engine
        from api.app import approval_engine, ApprovalGateType
        gate = approval_engine.create_gate("proj-api-test", ApprovalGateType.SECURITY, "API Security Review", "Review OAuth logic")

        # List approvals
        approvals = list_approvals("proj-api-test")
        self.assertEqual(len(approvals), 1)

        # Submit decision
        dec_schema = ApprovalDecisionSchema(approved=True, approver="Founder", feedback_notes="Approved via API test")
        updated = decide_approval(gate.gate_id, dec_schema)
        self.assertEqual(updated["status"], "APPROVED")

    def test_memory_and_reports_endpoints(self):
        mem = query_memory(q="Clean")
        self.assertIsInstance(mem, list)

        quality = get_quality_reports("proj-api-test")
        self.assertIsInstance(quality, list)

    def test_security_logs_endpoint(self):
        logs = get_security_logs()
        self.assertGreater(len(logs), 0)
        self.assertIn("agent_role", logs[0])

    def test_admin_users_endpoint(self):
        users = list_admin_users()
        self.assertGreater(len(users), 0)
        self.assertEqual(users[0]["role"], "SUPER_ADMIN")


if __name__ == "__main__":
    unittest.main()
