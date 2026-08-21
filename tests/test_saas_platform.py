"""
Tests for AI Factory SaaS Platform & Multi-Tenant Business Layer v0.17.0.
Validates tenant lifecycle, RBAC, subscriptions, usage metering, quota enforcement,
marketplace, API Gateway, dashboards, notifications, and SaaS security isolation.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# Ensure workspace root and factory-saas are in sys.path
workspace_dir = Path(__file__).resolve().parent.parent
saas_dir = workspace_dir / "factory-saas"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(workspace_dir), str(saas_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_saas.saas_engine import SaaSEngine
    from factory_saas.tenant_manager import TenantIsolationMode
    from factory_saas.role_manager import UserRole
    from factory_saas.plan_manager import SubscriptionPlanTier
except ImportError:
    from saas_engine import SaaSEngine
    from tenant_manager import TenantIsolationMode
    from role_manager import UserRole
    from plan_manager import SubscriptionPlanTier


class TestSaaSPlatform(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        self.engine = SaaSEngine()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Tenant & Organization Management
    # ------------------------------------------------------------------
    def test_tenant_and_organization_management(self):
        tenant = self.engine.tenant_manager.create_tenant("Acme Corp", TenantIsolationMode.MULTI_TENANT)
        self.assertIsNotNone(tenant["tenant_id"])
        self.assertEqual(tenant["organization"], "Acme Corp")

        org = self.engine.organization_manager.create_organization("Acme Corp", "owner@acme.com")
        self.assertEqual(org["name"], "Acme Corp")

        user = self.engine.user_manager.create_user("dev@acme.com", "Jane Developer", tenant["tenant_id"])
        self.assertEqual(user["email"], "dev@acme.com")

        team = self.engine.team_manager.create_team("Backend Engineers", org["org_id"])
        self.engine.team_manager.add_member_to_team(team["team_id"], "dev@acme.com")
        self.assertIn("dev@acme.com", team["members"])

    # ------------------------------------------------------------------
    # 2. RBAC & Invitations
    # ------------------------------------------------------------------
    def test_rbac_and_invitation_workflow(self):
        self.engine.role_manager.assign_role("admin@acme.com", UserRole.ADMIN)
        self.engine.role_manager.assign_role("viewer@acme.com", UserRole.VIEWER)

        self.assertTrue(self.engine.role_manager.has_permission("admin@acme.com", UserRole.DEVELOPER))
        self.assertFalse(self.engine.role_manager.has_permission("viewer@acme.com", UserRole.DEVELOPER))

        inv = self.engine.invitation_manager.invite_member("TNT-001", "new_dev@acme.com")
        self.assertEqual(inv["status"], "PENDING")
        self.assertTrue(self.engine.invitation_manager.accept_invitation(inv["invitation_token"]))

    # ------------------------------------------------------------------
    # 3. Authentication, Sessions & SSO
    # ------------------------------------------------------------------
    def test_authentication_and_sessions(self):
        self.engine.authentication_service.register_credentials("user@acme.com", "secret123")
        token = self.engine.authentication_service.authenticate("user@acme.com", "secret123")
        self.assertIsNotNone(token)

        sess_token = self.engine.session_manager.create_session("user@acme.com", "TNT-001")
        valid_sess = self.engine.session_manager.validate_session(sess_token)
        self.assertIsNotNone(valid_sess)

        sso_res = self.engine.identity_provider_manager.authenticate_sso("google", "oauth_token")
        self.assertTrue(sso_res["authenticated"])

    # ------------------------------------------------------------------
    # 4. Subscriptions, Billing & Invoices
    # ------------------------------------------------------------------
    def test_subscriptions_billing_and_invoices(self):
        sub = self.engine.subscription_manager.subscribe("TNT-001", SubscriptionPlanTier.PROFESSIONAL)
        self.assertEqual(sub["tier"], "PROFESSIONAL")

        upgraded = self.engine.subscription_manager.change_subscription("TNT-001", SubscriptionPlanTier.ENTERPRISE)
        self.assertEqual(upgraded["tier"], "ENTERPRISE")

        self.engine.billing_manager.add_credit("TNT-001", 500.0)
        self.assertEqual(self.engine.billing_manager.get_balance("TNT-001"), 500.0)

        inv = self.engine.invoice_manager.generate_invoice("TNT-001", [{"description": "Monthly Plan", "amount_usd": 299.0}])
        self.assertEqual(inv["total_amount_usd"], 299.0)

        pmt = self.engine.payment_manager.process_payment(inv["invoice_id"], 299.0)
        self.assertEqual(pmt["status"], "SUCCESS")

    # ------------------------------------------------------------------
    # 5. Usage Metering, Cost Analysis & Quotas
    # ------------------------------------------------------------------
    def test_usage_metering_costs_and_quotas(self):
        self.engine.usage_meter.record_usage("TNT-001", ai_tokens=50000, execution_seconds=3600.0)
        usage = self.engine.usage_meter.get_tenant_usage("TNT-001")
        self.assertEqual(usage["ai_tokens"], 50000.0)

        cost = self.engine.cost_analyzer.analyze_tenant_cost("TNT-001")
        self.assertGreater(cost["current_cost_usd"], 0.0)

        self.engine.subscription_manager.subscribe("TNT-001", SubscriptionPlanTier.FREE)
        quota_res = self.engine.quota_manager.check_quota("TNT-001", amount=1.0)
        self.assertTrue(quota_res["allowed"])

    # ------------------------------------------------------------------
    # 6. API Gateway & Feature Flags
    # ------------------------------------------------------------------
    def test_api_gateway_and_feature_flags(self):
        sess_token = self.engine.session_manager.create_session("user@acme.com", "TNT-001")
        gw_res = self.engine.api_gateway.route_request(sess_token, "/v1/projects", {"name": "p1"})
        self.assertEqual(gw_res["status_code"], 200)

        self.assertTrue(self.engine.feature_manager.is_feature_enabled("TNT-001", "ai_copilot"))
        self.engine.feature_manager.set_feature_flag("TNT-001", "experimental_feature", False)
        self.assertFalse(self.engine.feature_manager.is_feature_enabled("TNT-001", "experimental_feature"))

    # ------------------------------------------------------------------
    # 7. Marketplace (Plugins, Templates, Agents)
    # ------------------------------------------------------------------
    def test_marketplace_publishing_and_installation(self):
        plugin = self.engine.plugin_marketplace.publish_plugin("SecurityScanner", "FactoryTeam", "Scans code for vulns")
        self.assertEqual(plugin["category"], "PLUGIN")

        template = self.engine.template_marketplace.publish_template("ReactMicroFrontend", "FactoryTeam", "React MFE template")
        self.assertEqual(template["category"], "TEMPLATE")

        agent = self.engine.agent_marketplace.publish_agent("DevSecOpsAgent", "FactoryTeam", "Autonomous security agent")
        self.assertEqual(agent["category"], "AGENT")

        self.assertTrue(self.engine.marketplace_manager.install_item("TNT-001", plugin["item_id"]))

    # ------------------------------------------------------------------
    # 8. Audit, Compliance, Notifications & Security
    # ------------------------------------------------------------------
    def test_audit_compliance_notifications_security(self):
        audit_entry = self.engine.audit_manager.log_event("TNT-001", "admin@acme.com", "CREATE_PROJECT", "proj_99")
        self.assertEqual(audit_entry["status"], "SUCCESS")

        compliance = self.engine.compliance_manager.audit_compliance_posture("TNT-001")
        self.assertTrue(compliance["compliant"])

        notif = self.engine.notification_service.send_notification("TNT-001", "ALERT", "Quota Warning", "80% limit reached")
        self.assertEqual(notif["status"], "SENT")

        api_key = self.engine.saas_security.generate_tenant_api_key("TNT-001")
        self.assertTrue(self.engine.saas_security.validate_tenant_access("TNT-001", "TNT-001"))
        self.assertFalse(self.engine.saas_security.validate_tenant_access("TNT-001", "TNT-002"))

    # ------------------------------------------------------------------
    # 9. End-to-End Onboarding Workflow
    # ------------------------------------------------------------------
    def test_end_to_end_saas_onboarding(self):
        res = self.engine.onboard_new_organization("Globex Corp", "admin@globex.com", SubscriptionPlanTier.TEAM)
        self.assertEqual(res["status"], "ONBOARDED")

        platform_metrics = self.engine.get_platform_overview()
        self.assertIn("total_tenants_count", platform_metrics)


if __name__ == "__main__":
    unittest.main()
