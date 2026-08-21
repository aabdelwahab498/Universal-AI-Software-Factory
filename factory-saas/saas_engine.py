"""
SaaS Engine (v0.17.0)
Master Business Facade for the AI Factory SaaS Platform & Multi-Tenant Business Layer v0.17.0.
Unifies tenant management, organization hierarchy, subscriptions, billing, usage metering,
quota enforcement, marketplace extensions, customer/admin dashboards, notifications, and SaaS security.
"""

from typing import Dict, Any, List, Optional

try:
    from .tenant_manager import TenantManager, TenantIsolationMode
    from .organization_manager import OrganizationManager
    from .workspace_tenant_manager import WorkspaceTenantManager
    from .user_manager import UserManager
    from .team_manager import TeamManager
    from .role_manager import RoleManager, UserRole
    from .invitation_manager import InvitationManager
    from .authentication import AuthenticationService
    from .session_manager import SessionManager
    from .identity_provider import IdentityProviderManager
    from .subscription_manager import SubscriptionManager
    from .plan_manager import PlanManager, SubscriptionPlanTier
    from .billing_manager import BillingManager
    from .invoice_manager import InvoiceManager
    from .payment_manager import PaymentManager
    from .usage_meter import UsageMeter
    from .quota_manager import QuotaManager
    from .cost_analyzer import CostAnalyzer
    from .api_gateway import APIGateway
    from .tenant_router import TenantRouter
    from .feature_manager import FeatureManager
    from .marketplace_manager import MarketplaceManager
    from .plugin_marketplace import PluginMarketplace
    from .template_marketplace import TemplateMarketplace
    from .agent_marketplace import AgentMarketplace
    from .customer_dashboard import CustomerDashboard
    from .admin_dashboard import AdminDashboard
    from .analytics_engine import AnalyticsEngine
    from .audit_manager import AuditManager
    from .compliance_manager import ComplianceManager
    from .notification_service import NotificationService
    from .email_service import EmailService
    from .saas_security import SaaSSecurity
except ImportError:
    from tenant_manager import TenantManager, TenantIsolationMode
    from organization_manager import OrganizationManager
    from workspace_tenant_manager import WorkspaceTenantManager
    from user_manager import UserManager
    from team_manager import TeamManager
    from role_manager import RoleManager, UserRole
    from invitation_manager import InvitationManager
    from authentication import AuthenticationService
    from session_manager import SessionManager
    from identity_provider import IdentityProviderManager
    from subscription_manager import SubscriptionManager
    from plan_manager import PlanManager, SubscriptionPlanTier
    from billing_manager import BillingManager
    from invoice_manager import InvoiceManager
    from payment_manager import PaymentManager
    from usage_meter import UsageMeter
    from quota_manager import QuotaManager
    from cost_analyzer import CostAnalyzer
    from api_gateway import APIGateway
    from tenant_router import TenantRouter
    from feature_manager import FeatureManager
    from marketplace_manager import MarketplaceManager
    from plugin_marketplace import PluginMarketplace
    from template_marketplace import TemplateMarketplace
    from agent_marketplace import AgentMarketplace
    from customer_dashboard import CustomerDashboard
    from admin_dashboard import AdminDashboard
    from analytics_engine import AnalyticsEngine
    from audit_manager import AuditManager
    from compliance_manager import ComplianceManager
    from notification_service import NotificationService
    from email_service import EmailService
    from saas_security import SaaSSecurity


class SaaSEngine:
    """
    Master Business Facade for Enterprise SaaS Operations (v0.17.0).
    Coordinates tenant lifecycle, multi-tenant RBAC, billing, quotas, marketplace, and SaaS security.
    """

    def __init__(self):
        self.tenant_manager = TenantManager()
        self.organization_manager = OrganizationManager()
        self.workspace_tenant_manager = WorkspaceTenantManager()
        self.user_manager = UserManager()
        self.team_manager = TeamManager()
        self.role_manager = RoleManager()
        self.invitation_manager = InvitationManager()
        self.authentication_service = AuthenticationService()
        self.session_manager = SessionManager()
        self.identity_provider_manager = IdentityProviderManager()
        self.plan_manager = PlanManager()
        self.subscription_manager = SubscriptionManager(plan_manager=self.plan_manager)
        self.billing_manager = BillingManager()
        self.invoice_manager = InvoiceManager()
        self.payment_manager = PaymentManager()
        self.usage_meter = UsageMeter()
        self.quota_manager = QuotaManager(
            usage_meter=self.usage_meter,
            subscription_manager=self.subscription_manager
        )
        self.cost_analyzer = CostAnalyzer(usage_meter=self.usage_meter)
        self.api_gateway = APIGateway(
            session_manager=self.session_manager,
            quota_manager=self.quota_manager
        )
        self.tenant_router = TenantRouter()
        self.feature_manager = FeatureManager()
        self.marketplace_manager = MarketplaceManager()
        self.plugin_marketplace = PluginMarketplace(marketplace_manager=self.marketplace_manager)
        self.template_marketplace = TemplateMarketplace(marketplace_manager=self.marketplace_manager)
        self.agent_marketplace = AgentMarketplace(marketplace_manager=self.marketplace_manager)
        self.customer_dashboard = CustomerDashboard(
            usage_meter=self.usage_meter,
            cost_analyzer=self.cost_analyzer
        )
        self.admin_dashboard = AdminDashboard(
            tenant_manager=self.tenant_manager,
            billing_manager=self.billing_manager
        )
        self.analytics_engine = AnalyticsEngine()
        self.audit_manager = AuditManager()
        self.compliance_manager = ComplianceManager()
        self.notification_service = NotificationService()
        self.email_service = EmailService()
        self.saas_security = SaaSSecurity()

    def onboard_new_organization(
        self,
        org_name: str,
        admin_email: str,
        plan_tier: SubscriptionPlanTier = SubscriptionPlanTier.DEVELOPER
    ) -> Dict[str, Any]:
        """Onboards a new enterprise organization customer."""
        tenant = self.tenant_manager.create_tenant(
            organization_name=org_name,
            admin_email=admin_email
        )
        tenant_id = tenant["tenant_id"]

        org = self.organization_manager.create_organization(org_name, admin_email)
        user = self.user_manager.create_user(admin_email, "Admin User", tenant_id)
        self.role_manager.assign_role(admin_email, UserRole.OWNER)

        sub = self.subscription_manager.subscribe(tenant_id, plan_tier)

        self.audit_manager.log_event(tenant_id, admin_email, "ONBOARD_ORG", f"org_{org['org_id']}")
        self.notification_service.send_notification(
            tenant_id=tenant_id,
            event_type="WELCOME",
            title="Welcome to AI Factory SaaS Platform",
            message=f"Organization '{org_name}' successfully provisioned."
        )

        return {
            "tenant_id": tenant_id,
            "organization": org,
            "admin_user": user,
            "subscription": sub,
            "status": "ONBOARDED"
        }

    def get_platform_overview(self) -> Dict[str, Any]:
        """Returns super-admin platform overview analytics."""
        return self.admin_dashboard.get_platform_metrics()
