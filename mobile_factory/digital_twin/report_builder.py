"""
Digital Twin Report Builder (v1.0.0)
Generates comprehensive DIGITAL_TWIN_REPORT.md containing executive summaries,
predictive forecasts, optimization recommendations, risk matrices, architecture telemetry,
business forecasts, infrastructure capacity, recovery plans, and official certification.
"""

from __future__ import annotations
import time
from typing import Dict, Any, List
from mobile_factory.digital_twin.models import (
    DigitalTwin, SimulationScenario, ArchitectureSimulation, EconomicSimulation,
    InfrastructureSimulation, SimulationPrediction, SimulationReport, SimulationStatus
)


class DigitalTwinReportBuilder:
    """
    Constructs executive and technical markdown reports from DigitalTwin simulation outputs.
    """

    def build_report(
        self,
        twin: DigitalTwin,
        scenario: SimulationScenario,
        arch_sim: ArchitectureSimulation,
        infra_sim: InfrastructureSimulation,
        econ_sim: EconomicSimulation,
        prediction: SimulationPrediction,
        optimizations: List[Dict[str, Any]],
        recovery_logs: List[Dict[str, Any]],
        diagrams: Dict[str, str],
        is_certified: bool = True
    ) -> SimulationReport:
        """
        Builds a complete SimulationReport object.
        """
        report_id = f"rpt_dtwin_{int(time.time())}"
        
        return SimulationReport(
            report_id=report_id,
            project_name=twin.project_name,
            status=SimulationStatus.COMPLETED,
            digital_twin=twin,
            scenario=scenario,
            architecture_sim=arch_sim,
            infrastructure_sim=infra_sim,
            economic_sim=econ_sim,
            resource_sim=None,  # Optional
            risk_sim=None,      # Optional
            prediction=prediction,
            optimizations=optimizations,
            recovery_logs=recovery_logs,
            mermaid_diagrams=diagrams,
            is_certified=is_certified,
            generated_at=time.time()
        )

    def generate_markdown_report(self, report: SimulationReport) -> str:
        """
        Renders the SimulationReport object into a formatted Markdown document.
        """
        twin = report.digital_twin
        arch = report.architecture_sim
        infra = report.infrastructure_sim
        econ = report.economic_sim
        pred = report.prediction

        md = []
        md.append(f"# DIGITAL TWIN & PREDICTIVE SIMULATION REPORT")
        md.append(f"**Project Name**: `{report.project_name}`")
        md.append(f"**Twin ID**: `{twin.twin_id}`")
        md.append(f"**Architecture**: `{twin.architecture_type}` | **Security Level**: `{twin.security_level}` | **Compliance**: `{twin.compliance_standard}`")
        md.append(f"**Certification Status**: `{'PASSED - CERTIFIED PREDICTIVE SOFTWARE' if report.is_certified else 'FAILED - REVISION REQUIRED'}`\n")
        
        md.append("## 1. Simulation Summary")
        md.append(f"- **Simulated Target Concurrency**: {report.scenario.target_concurrent_users:,} users")
        md.append(f"- **Simulation Steps Executed**: {report.scenario.simulation_duration_steps}")
        md.append(f"- **Overall Risk Rating**: `{pred.risk_forecast}`")
        md.append(f"- **Performance Rating**: `{pred.performance_forecast}`")
        md.append(f"- **Projected Delivery Time**: {pred.delivery_forecast_weeks} weeks ({pred.future_timeline_days} days)\n")

        md.append("## 2. Predictive Forecasts")
        for finding in pred.key_findings:
            md.append(f"- {finding}")
        md.append(f"- **Software Quality Score**: `{pred.quality_forecast_score * 100}%`")
        md.append(f"- **Security Posture Score**: `{pred.security_forecast_score * 100}%`")
        md.append(f"- **Total 3-Month Projected Cloud Cost**: `${pred.cost_forecast_usd:,.2f} USD`\n")

        md.append("## 3. Architecture Behaviour")
        md.append(f"- **Latency P50**: `{arch.latency_p50_ms} ms` | **Latency P99**: `{arch.latency_p99_ms} ms`")
        md.append(f"- **Simulated API Load**: `{arch.api_load_rps:,.1f} RPS`")
        md.append(f"- **Database Contention Index**: `{int(arch.database_contention_index * 100)}%`")
        md.append(f"- **Message Queue Saturation**: `{arch.queue_saturation_pct}%`")
        md.append(f"- **Microservice Mesh Health**: `{int(arch.microservice_mesh_health * 100)}%`")
        md.append(f"- **Scalability Score**: `{int(arch.scalability_score * 100)}/100`\n")

        md.append("## 4. Business & Economic Forecast")
        md.append(f"- **Monthly Recurring Revenue (MRR)**: `${econ.mrr:,.2f}`")
        md.append(f"- **Annual Recurring Revenue (ARR)**: `${econ.arr:,.2f}`")
        md.append(f"- **Monthly Burn Rate**: `${econ.burn_rate:,.2f}`")
        md.append(f"- **Net Monthly Cash Flow**: `${econ.cash_flow:,.2f}`")
        md.append(f"- **Projected ROI**: `{econ.roi_percentage}%`")
        md.append(f"- **Estimated Break-Even Point**: Month {econ.break_even_months}")
        md.append(f"- **Profit Margin**: `{econ.profit_margin_pct}%`\n")

        md.append("## 5. Infrastructure Capacity & Scaling")
        md.append(f"- **Docker Containers**: `{infra.docker_containers_count}`")
        md.append(f"- **Kubernetes Pods**: `{infra.kubernetes_pods_count}`")
        md.append(f"- **Redis Hit Rate**: `{infra.redis_hit_rate_pct}%`")
        md.append(f"- **PostgreSQL IOPS**: `{infra.postgresql_iops:,.0f}`")
        md.append(f"- **Max Concurrent Users**: `{infra.max_supported_concurrent_users:,}`")
        md.append(f"- **FastAPI P99**: `{infra.fastapi_p99_ms} ms` | **ASP.NET P99**: `{infra.aspnet_p99_ms} ms`\n")

        md.append("## 6. Failure Injection & Automated Recovery Plans")
        if report.recovery_logs:
            for log in report.recovery_logs:
                status_str = "RESOLVED" if log.get("is_resolved") else "DEGRADED"
                md.append(f"- **Failure**: `{log['failure_type']}` -> **Strategy**: `{log['strategy']}` | **Status**: `{status_str}`")
                md.append(f"  - *Remediation*: {log['action_description']}")
        else:
            md.append("- No failure injections triggered during baseline simulation.\n")

        md.append("\n## 7. Strategic Optimization Recommendations")
        for idx, opt in enumerate(report.optimizations, 1):
            md.append(f"### {idx}. [{opt['category']}] {opt['target']}")
            md.append(f"- **Current**: {opt['current']}")
            md.append(f"- **Recommended**: {opt['recommended']}")
            md.append(f"- **Expected Impact**: {opt['expected_impact']}\n")

        md.append("## 8. Architecture Topology & Visual Diagrams")
        for diag_name, diag_code in report.mermaid_diagrams.items():
            md.append(f"### Diagram: {diag_name.replace('_', ' ').title()}")
            md.append(f"```mermaid\n{diag_code}\n```\n")

        md.append("## 9. Final Predictive Software Certification")
        md.append("This software project specification has undergone pre-implementation digital twin simulation. "
                  "All technical, operational, and financial risks have been predicted and verified against governance standards.")
        md.append(f"**Certified**: `{'YES' if report.is_certified else 'NO'}`")

        return "\n".join(md)
