"""
Tests for Production-Ready Enterprise Cloud Platform v0.18.0.
Validates cloud runtime, autoscaling, service mesh, observability, reliability, self-healing,
configuration, secret rotation, AIOps, admin center, and tenant production readiness.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# Ensure workspace root and factory-production are in sys.path
workspace_dir = Path(__file__).resolve().parent.parent
prod_dir = workspace_dir / "factory-production"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(workspace_dir), str(prod_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_production.production_engine import ProductionEngine
    from factory_production.configuration.environment_manager import TargetEnvironment
except ImportError:
    from production_engine import ProductionEngine
    from configuration.environment_manager import TargetEnvironment


class TestProductionPlatform(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        self.engine = ProductionEngine()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Cloud Native Runtime
    # ------------------------------------------------------------------
    def test_cloud_runtime_operations(self):
        cls = self.engine.cluster_manager.register_cluster("k8s-stage", "us-west-2")
        self.assertEqual(cls["name"], "k8s-stage")

        mesh = self.engine.service_mesh.configure_traffic_split("auth_service", canary_weight_pct=20.0)
        self.assertEqual(mesh["canary_weight_pct"], 20.0)

        pod = self.engine.container_orchestrator.launch_container_pod("web_pod", "nginx:latest")
        self.assertEqual(pod["phase"], "RUNNING")

        drain = self.engine.node_manager.drain_node("worker-01")
        self.assertEqual(drain["status"], "DRAINED")

        probe = self.engine.health_manager.check_health_probes("web_pod")
        self.assertTrue(probe["healthy"])

        hpa = self.engine.autoscaling.evaluate_hpa("web_pod", current_cpu_pct=88.0)
        self.assertEqual(hpa["action"], "SCALE_UP")

    # ------------------------------------------------------------------
    # 2. Enterprise Observability Platform
    # ------------------------------------------------------------------
    def test_observability_platform(self):
        span = self.engine.tracing.create_span("process_payment")
        self.assertIsNotNone(span["trace_id"])

        log_rec = self.engine.log_aggregation.ingest_log("ERROR", "Connection refused")
        self.assertEqual(log_rec["level"], "ERROR")

        self.engine.metrics_engine.increment_counter("http_requests_total")
        metrics = self.engine.metrics_engine.export_metrics()
        self.assertEqual(metrics["counters"]["http_requests_total"], 1.0)

        anomaly = self.engine.anomaly_detector.detect_anomalies("response_time", [10.0, 12.0, 15.0, 450.0])
        self.assertTrue(anomaly["anomaly_detected"])

        slo = self.engine.sla_monitor.get_slo_status()
        self.assertEqual(slo["status"], "COMPLIANT")

    # ------------------------------------------------------------------
    # 3. Production Reliability Engine
    # ------------------------------------------------------------------
    def test_reliability_and_self_healing(self):
        chaos = self.engine.chaos_engineering.inject_chaos_experiment("LATENCY_SPIKE")
        self.assertEqual(chaos["status"], "EXECUTED")

        sim = self.engine.failure_simulator.simulate_regional_outage("us-east-1")
        self.assertTrue(sim["traffic_diverted"])

        heal = self.engine.self_healing.trigger_self_healing("backend_pod", "OOMKilled")
        self.assertEqual(heal["status"], "HEALED")

        dr = self.engine.disaster_recovery.trigger_dr_failover("us-east-1", "us-west-2")
        self.assertEqual(dr["status"], "FAILOVER_SUCCESSFUL")

        bk = self.engine.backup_orchestrator.trigger_backup("prod_namespace")
        self.assertEqual(bk["status"], "COMPLETED")

        ha = self.engine.availability_manager.verify_ha_posture()
        self.assertTrue(ha["ha_enabled"])

    # ------------------------------------------------------------------
    # 4. Enterprise Configuration Management
    # ------------------------------------------------------------------
    def test_configuration_management(self):
        self.engine.config_registry.set_config("DB_MAX_CONN", 100)
        self.assertEqual(self.engine.config_registry.get_config("DB_MAX_CONN"), 100)

        prof = self.engine.environment_manager.get_environment_profile(TargetEnvironment.PRODUCTION)
        self.assertEqual(prof["replicas"], 8)

        self.assertTrue(self.engine.feature_flags.is_enabled("ai_copilot_v2"))

        rot = self.engine.secret_rotation.rotate_secret("DB_PASSWORD")
        self.assertEqual(rot["status"], "ROTATED")

        helm = self.engine.deployment_config.generate_helm_values("backend_api")
        self.assertEqual(helm["appName"], "backend_api")

    # ------------------------------------------------------------------
    # 5. AIOps Center
    # ------------------------------------------------------------------
    def test_aiops_center(self):
        pred = self.engine.incident_predictor.predict_incidents(memory_trend_pct=92.0)
        self.assertEqual(pred["predicted_incident_risk"], "HIGH")

        rca = self.engine.root_cause_ai.analyze_root_cause("INC-101", ["Trace error 500"])
        self.assertIsNotNone(rca["root_cause_summary"])

        perf = self.engine.performance_predictor.predict_performance_impact("v1.18.0")
        self.assertFalse(perf["regression_detected"])

        cap = self.engine.capacity_predictor.forecast_capacity_needs(15.0)
        self.assertEqual(cap["forecast_days"], 30)

        opt = self.engine.optimization_advisor.generate_recommendations()
        self.assertGreater(opt["monthly_savings_usd"], 0)

    # ------------------------------------------------------------------
    # 6. Enterprise Admin Center & Dashboard
    # ------------------------------------------------------------------
    def test_admin_center_and_health_overview(self):
        vitals = self.engine.system_dashboard.get_system_vitals()
        self.assertEqual(vitals["platform_status"], "HEALTHY")

        readiness = self.engine.tenant_operations.verify_tenant_production_readiness("TNT-001")
        self.assertTrue(readiness["production_ready"])

        soc = self.engine.security_operations_center.get_security_posture()
        self.assertEqual(soc["threat_level"], "LOW")

        finops = self.engine.cost_control_center.get_cloud_cost_summary()
        self.assertEqual(finops["finops_status"], "WITHIN_BUDGET")

        comp = self.engine.compliance_center.get_compliance_status()
        self.assertEqual(comp["SOC2_TYPE_II"], "VERIFIED")

        overview = self.engine.get_platform_health_overview()
        self.assertEqual(overview["status"], "PRODUCTION_READY")


if __name__ == "__main__":
    unittest.main()
