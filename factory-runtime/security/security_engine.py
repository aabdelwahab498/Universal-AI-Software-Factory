from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    SecurityScanStarted,
    SecurityIssueFound,
    PermissionDenied,
    PolicyViolation,
    ThreatDetected,
    AgentBlocked,
    AuditRecorded,
    ComplianceChecked
)

from .identity_manager import IdentityManager, IdentityType, IdentityRecord
from .access_control import AccessControl, SecurityRole
from .permission_engine import PermissionEngine, PermissionAction
from .secrets_manager import SecretsManager, SecretType, SecretRecord
from .encryption_manager import EncryptionManager
from .audit_logger import AuditLogger, AuditRecord
from .policy_engine import PolicyEngine, PolicyEvaluationResult
from .prompt_security import PromptSecurity, PromptSecurityCheck
from .agent_security import AgentSecurity, AgentSecurityReport
from .code_security_analyzer import CodeSecurityAnalyzer, CodeSecurityFinding
from .vulnerability_scanner import VulnerabilityScanner, VulnerabilityScanResult
from .dependency_scanner import DependencyScanner, DependencyScanReport
from .runtime_guardian import RuntimeGuardian, GuardianAction, GuardianResponse
from .compliance_engine import ComplianceEngine, ComplianceFramework, ComplianceReport
from .risk_analyzer import RiskAnalyzer, ProjectRiskAssessment
from .security_reporter import SecurityReporter, ExecutiveSecurityDashboard

class SecurityEngine:
    """
    Master Gateway & Facade for the Security, Governance & Compliance Engine (Runtime v0.11.0).
    Orchestrates IAM, fine-grained permissions, encrypted secret storage, tamper-evident audit logs,
    policy enforcement, prompt injection detection, static code analysis, vulnerability scanning,
    runtime guardian containment, compliance audits, and executive security dashboards.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.identity_manager = IdentityManager()
        self.access_control = AccessControl()
        self.permission_engine = PermissionEngine(access_control=self.access_control)
        self.encryption_manager = EncryptionManager()
        self.secrets_manager = SecretsManager(encryption_manager=self.encryption_manager)
        self.audit_logger = AuditLogger()
        self.policy_engine = PolicyEngine()
        self.prompt_security = PromptSecurity()
        self.agent_security = AgentSecurity()
        self.code_analyzer = CodeSecurityAnalyzer()
        self.vulnerability_scanner = VulnerabilityScanner()
        self.dependency_scanner = DependencyScanner()
        self.runtime_guardian = RuntimeGuardian()
        self.compliance_engine = ComplianceEngine()
        self.risk_analyzer = RiskAnalyzer()
        self.security_reporter = SecurityReporter()

    def register_identity(self, name: str, identity_type: IdentityType, roles: List[SecurityRole], custom_id: Optional[str] = None) -> IdentityRecord:
        rec = self.identity_manager.register_identity(name, identity_type, custom_id=custom_id)
        for r in roles:
            self.access_control.assign_role(rec.identity_id, r)
        return rec

    def check_permission(self, identity_id: str, action: PermissionAction, resource_path: Optional[str] = None) -> bool:
        allowed = self.permission_engine.check_permission(identity_id, action, resource_path)
        if not allowed:
            self.event_bus.publish_sync(PermissionDenied(payload={"identity_id": identity_id, "action": action.value, "resource": resource_path}))
            self.audit_logger.record_action(identity_id, action.value, resource_path or "system", result="DENIED")
        return allowed

    def store_secret(self, name: str, plain_value: str, secret_type: SecretType = SecretType.API_KEY) -> SecretRecord:
        return self.secrets_manager.store_secret(name, plain_value, secret_type=secret_type)

    def evaluate_policy(self, actor: str, action: str, resource: str, context: Optional[Dict[str, Any]] = None) -> PolicyEvaluationResult:
        res = self.policy_engine.evaluate_action(actor, action, resource, context)
        if not res.allowed:
            self.event_bus.publish_sync(PolicyViolation(payload={"actor": actor, "action": action, "policy": res.policy_name}))
        return res

    def sanitize_prompt(self, prompt_text: str) -> PromptSecurityCheck:
        chk = self.prompt_security.check_prompt(prompt_text)
        if not chk.is_safe:
            self.event_bus.publish_sync(ThreatDetected(payload={"threat_type": "PromptInjection", "risk_level": chk.risk_level}))
        return chk

    def run_full_security_scan(self, project_id: str, code_content: str, manifest_content: str) -> ExecutiveSecurityDashboard:
        self.event_bus.publish_sync(SecurityScanStarted(payload={"project_id": project_id}))

        # 1. Code analysis
        findings = self.code_analyzer.analyze_code(code_content)
        for f in findings:
            self.event_bus.publish_sync(SecurityIssueFound(payload={"rule_id": f.rule_id, "severity": f.severity}))

        # 2. Dependency scanning
        dep_report = self.dependency_scanner.scan_dependencies(manifest_content)

        # 3. Risk calculation
        risk_assessment = self.risk_analyzer.calculate_project_risk(
            project_id=project_id,
            security_findings_count=len(findings),
            dependency_vulns_count=len(dep_report.vulnerable_packages)
        )

        # 4. Compliance check
        compliance_report = self.compliance_engine.check_compliance(
            framework=ComplianceFramework.OWASP,
            security_findings_count=len(findings)
        )
        self.event_bus.publish_sync(ComplianceChecked(payload={"project_id": project_id, "passed": compliance_report.passed}))

        # 5. Executive dashboard
        return self.security_reporter.generate_dashboard(
            project_id=project_id,
            risk_assessment=risk_assessment,
            compliance_report=compliance_report,
            findings=findings
        )
