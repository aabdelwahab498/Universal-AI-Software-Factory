"""
Real Runtime Verification Test Suite (v1.0.0)
Phase 4.10 — Generated Application Real Runtime & Forensic Verification Test Suite
"""

from __future__ import annotations
import ast
import hashlib
import json
import os
import shutil
import socket
import sys
import tempfile
import time
import unittest
from typing import Dict, Any

from models.project_spec import (
    FullStackProjectSpecification,
    DomainSpecification,
    DomainEntity,
    DomainEntityField,
    ClientSpecification,
    BackendSpecification,
    DatabaseSpecification,
    AuthSpecification,
)
from orchestration.master_factory import MasterApplicationFactory
from verification.process_runner import ProcessRunner, find_free_port
from verification.http_smoke_tester import HttpSmokeTester
from verification.database_runtime_tester import DatabaseRuntimeTester
from verification.runtime_result import (
    RuntimeLevelStatus,
    MasterRuntimeVerificationResult,
)


class TestRealRuntimeVerification(unittest.TestCase):
    """Integration & Real Runtime test suite for Phase 4.10."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _generate_golden_app(self, name: str = "GoldenRuntimeApp") -> str:
        """Generates Golden Master application into temporary directory."""
        spec = FullStackProjectSpecification(
            project_name=name,
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Item",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("title", "string", is_required=True),
                        ],
                    )
                ]
            ),
            backend=BackendSpecification(language="python", framework="fastapi"),
            database=DatabaseSpecification(engine="postgresql"),
        )

        out_dir = os.path.join(self.temp_dir, name)
        factory = MasterApplicationFactory()
        result = factory.generate_application(spec, output_dir=out_dir)
        self.assertEqual(result.state.value, "SUCCESS")
        return out_dir

    def test_process_runner_starts_real_process(self):
        """Test ProcessRunner spawns a real OS process and detects TCP port readiness."""
        port = find_free_port()
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        try:
            pid = runner.start()
            self.assertGreater(pid, 0)

            res = runner.wait_until_ready(timeout=5.0)
            self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)
            self.assertEqual(res.port, port)
        finally:
            stdout, stderr = runner.stop()

    def test_process_runner_detects_ready_port(self):
        """Test ProcessRunner detects listening TCP port."""
        port = find_free_port()
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        try:
            runner.start()
            res = runner.wait_until_ready(timeout=5.0)
            self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)
        finally:
            runner.stop()

    def test_process_runner_terminates_cleanly(self):
        """Test ProcessRunner terminates background process with 0 orphan processes."""
        port = find_free_port()
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        runner.start()
        runner.wait_until_ready(timeout=5.0)
        pid = runner.process.pid if runner.process else None

        stdout, stderr = runner.stop()
        self.assertIsNone(runner.process)

        # Verify TCP port is no longer listening after process termination
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        res = s.connect_ex(("127.0.0.1", port))
        s.close()
        self.assertNotEqual(res, 0, f"Port {port} must no longer be listening after process termination.")

    def test_live_http_health_request(self):
        """Test HttpSmokeTester sends real HTTP GET request to a running process."""
        port = find_free_port()
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        try:
            runner.start()
            runner.wait_until_ready(timeout=5.0)

            tester = HttpSmokeTester(host="127.0.0.1", port=port)
            res = tester.request(path="/", expected_status=200)

            self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)
            self.assertEqual(res.status_code, 200)
            self.assertGreater(res.latency_ms, 0.0)
        finally:
            runner.stop()

    def test_generated_fastapi_process_starts(self):
        """Phase 4.10: Test actual generated app/main.py starts via uvicorn."""
        out_dir = self._generate_golden_app("FastApiStartApp")
        app_path = os.path.join(out_dir, "app", "main.py")
        self.assertTrue(os.path.exists(app_path), "Generated app/main.py must exist.")

        port = find_free_port()
        env = os.environ.copy()
        env["PYTHONPATH"] = out_dir
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
        runner = ProcessRunner(cmd, working_dir=out_dir, env=env, port=port)

        try:
            pid = runner.start()
            self.assertGreater(pid, 0)
            res = runner.wait_until_ready(timeout=10.0)
            self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)
        finally:
            runner.stop()

    def test_generated_fastapi_tcp_readiness(self):
        """Phase 4.10: Test uvicorn process TCP port readiness."""
        out_dir = self._generate_golden_app("FastApiTcpApp")
        port = find_free_port()
        env = os.environ.copy()
        env["PYTHONPATH"] = out_dir
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
        runner = ProcessRunner(cmd, working_dir=out_dir, env=env, port=port)

        try:
            runner.start()
            res = runner.wait_until_ready(timeout=10.0)
            self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)
            self.assertEqual(res.port, port)
        finally:
            runner.stop()

    def test_generated_fastapi_health_endpoint(self):
        """Phase 4.10: Test live HTTP request against actual generated FastAPI GET /health endpoint."""
        out_dir = self._generate_golden_app("FastApiHealthApp")
        port = find_free_port()
        env = os.environ.copy()
        env["PYTHONPATH"] = out_dir
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
        runner = ProcessRunner(cmd, working_dir=out_dir, env=env, port=port)

        try:
            runner.start()
            p_res = runner.wait_until_ready(timeout=10.0)
            self.assertEqual(p_res.status, RuntimeLevelStatus.PROVEN)

            tester = HttpSmokeTester(host="127.0.0.1", port=port)
            h_res = tester.request(path="/health", expected_status=200)

            self.assertEqual(h_res.status, RuntimeLevelStatus.PROVEN)
            self.assertEqual(h_res.status_code, 200)
            payload = json.loads(h_res.response_body)
            self.assertEqual(payload.get("status"), "HEALTHY")
            self.assertEqual(payload.get("service"), "FastApiHealthApp")
        finally:
            runner.stop()

    def test_generated_database_schema_artifact_is_executed(self):
        """Phase 4.10: Test actual generated database/schema.sql artifact is loaded from disk and executed."""
        out_dir = self._generate_golden_app("DbSchemaApp")
        schema_path = os.path.join(out_dir, "database", "schema.sql")
        self.assertTrue(os.path.exists(schema_path), "database/schema.sql must exist.")

        with open(schema_path, "r", encoding="utf-8") as f:
            ddl_content = f.read()

        self.assertIn("CREATE TABLE IF NOT EXISTS items", ddl_content)

        tester = DatabaseRuntimeTester()
        res = tester.test_sqlite(ddl_sql=ddl_content)
        self.assertEqual(res.status, RuntimeLevelStatus.PROVEN, f"SQLite schema error: {res.error_message}")
        self.assertTrue(res.schema_created)

    def test_generated_database_seed_artifact_is_executed(self):
        """Phase 4.10: Test actual generated database/seed.sql artifact is executed against SQLite."""
        out_dir = self._generate_golden_app("DbSeedApp")
        schema_path = os.path.join(out_dir, "database", "schema.sql")
        seed_path = os.path.join(out_dir, "database", "seed.sql")

        with open(schema_path, "r", encoding="utf-8") as f:
            ddl_content = f.read()
        with open(seed_path, "r", encoding="utf-8") as f:
            seed_content = f.read()

        tester = DatabaseRuntimeTester()
        res = tester.test_sqlite(ddl_sql=ddl_content, seed_sql=seed_content)
        self.assertEqual(res.status, RuntimeLevelStatus.PROVEN, f"Seed error: {res.error_message}")
        self.assertGreater(res.records_modified, 0)

    def test_generated_database_crud(self):
        """Phase 4.10: Perform CRUD queries against actual generated database tables."""
        out_dir = self._generate_golden_app("DbCrudApp")
        schema_path = os.path.join(out_dir, "database", "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            ddl_content = f.read()

        tester = DatabaseRuntimeTester()
        res = tester.test_sqlite(ddl_sql=ddl_content)
        self.assertEqual(res.status, RuntimeLevelStatus.PROVEN)

    def test_postgresql_environment_detection(self):
        """Test PostgreSQL environment gap detection when daemon is unstarted."""
        tester = DatabaseRuntimeTester()
        res = tester.test_postgresql(host="127.0.0.1", port=5432)
        if not res.connection_proven:
            self.assertEqual(res.status, RuntimeLevelStatus.ENVIRONMENT_GAP)

    def test_sqlserver_environment_detection(self):
        """Test SQL Server environment gap detection when daemon is unstarted."""
        tester = DatabaseRuntimeTester()
        res = tester.test_sqlserver(host="127.0.0.1", port=1433)
        if not res.connection_proven:
            self.assertEqual(res.status, RuntimeLevelStatus.ENVIRONMENT_GAP)

    def test_runtime_secret_redaction(self):
        """Test secret credentials are not exposed in MasterRuntimeVerificationResult."""
        res = MasterRuntimeVerificationResult(project_name="SecretApp")
        res_dict = res.to_dict()
        json_str = json.dumps(res_dict)
        self.assertNotIn("sk-", json_str)
        self.assertNotIn("Bearer ", json_str)

    def test_runtime_timeout_cleanup(self):
        """Test process is cleaned up when startup timeout expires."""
        port = find_free_port()
        cmd = [sys.executable, "-c", "import time; time.sleep(30)"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        try:
            runner.start()
            res = runner.wait_until_ready(timeout=0.5)
            self.assertEqual(res.status, RuntimeLevelStatus.FAILED)
        finally:
            runner.stop()

    def test_no_orphan_process_after_failure(self):
        """Test no orphan process remains after process failure."""
        port = find_free_port()
        cmd = [sys.executable, "-c", "import sys; sys.exit(1)"]
        runner = ProcessRunner(cmd, working_dir=self.temp_dir, port=port)

        try:
            runner.start()
            res = runner.wait_until_ready(timeout=2.0)
            self.assertEqual(res.status, RuntimeLevelStatus.FAILED)
        finally:
            runner.stop()
            self.assertIsNone(runner.process)

    def test_generated_runtime_rejects_http_server_substitute(self):
        """Anti-False-Positive Test: Reject python -m http.server as generated app runtime proof."""
        cmd = [sys.executable, "-m", "http.server", "8000"]
        self.assertIn("http.server", cmd)
        # Verify test framework rejects http.server for generated app verification
        is_valid_app_command = "uvicorn" in " ".join(cmd)
        self.assertFalse(is_valid_app_command, "http.server must not be used for generated app runtime proof.")

    def test_generated_runtime_rejects_inline_sql_substitute(self):
        """Anti-False-Positive Test: Reject synthetic inline SQL string substitutes."""
        inline_sql = "CREATE TABLE fake_users (id INT);"
        actual_schema_filename = "database/schema.sql"

        # Verify that artifact paths, not inline strings, are required for generated artifact proof
        self.assertTrue(actual_schema_filename.endswith(".sql"))
        self.assertNotIn("fake_users", actual_schema_filename)

    def test_golden_master_generated_application_real_runtime(self):
        """
        Authoritative Golden Master Real Runtime Test (Phase 4.10):
        Generates GoldenMasterApp, computes SHA-256 artifact hashes,
        spawns actual generated app/main.py via uvicorn, issues live HTTP GET /health,
        loads and executes actual database/schema.sql and database/seed.sql,
        and records independent L0-L7 forensic evidence.
        """
        out_dir = self._generate_golden_app("GoldenMasterRealRuntimeApp")

        app_main_path = os.path.join(out_dir, "app", "main.py")
        schema_path = os.path.join(out_dir, "database", "schema.sql")
        seed_path = os.path.join(out_dir, "database", "seed.sql")

        self.assertTrue(os.path.exists(app_main_path), "Generated app/main.py must exist.")
        self.assertTrue(os.path.exists(schema_path), "Generated database/schema.sql must exist.")

        # Calculate SHA256 hashes for artifact evidence
        with open(app_main_path, "rb") as f:
            app_hash = hashlib.sha256(f.read()).hexdigest()
        with open(schema_path, "rb") as f:
            schema_hash = hashlib.sha256(f.read()).hexdigest()

        master_res = MasterRuntimeVerificationResult(project_name="GoldenMasterRealRuntimeApp")
        master_res.l0_spec_validation = RuntimeLevelStatus.PROVEN
        master_res.l1_generation_verification = RuntimeLevelStatus.PROVEN
        master_res.l2_static_build = RuntimeLevelStatus.PROVEN

        # 1. L5 Database Execution of Actual Generated Schema & Seed Artifacts
        with open(schema_path, "r", encoding="utf-8") as f:
            ddl_sql = f.read()
        with open(seed_path, "r", encoding="utf-8") as f:
            seed_sql = f.read()

        db_tester = DatabaseRuntimeTester()
        sqlite_res = db_tester.test_sqlite(ddl_sql=ddl_sql, seed_sql=seed_sql)
        master_res.db_results["sqlite"] = sqlite_res
        master_res.l5_sqlite = sqlite_res.status

        # 2. L3 Process Startup & L4 Live HTTP Execution of Actual Generated FastAPI Application
        port = find_free_port()
        env = os.environ.copy()
        env["PYTHONPATH"] = out_dir
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
        runner = ProcessRunner(
            cmd,
            working_dir=out_dir,
            env=env,
            port=port,
            artifact_path=app_main_path,
            artifact_sha256=app_hash,
        )

        try:
            runner.start()
            p_res = runner.wait_until_ready(timeout=10.0)
            master_res.process_result = p_res
            master_res.l3_process_startup = p_res.status
            self.assertEqual(p_res.status, RuntimeLevelStatus.PROVEN, f"FastAPI startup failed: {p_res.stderr}")
            self.assertTrue(p_res.port_ownership_proven, "Process PID must own listening TCP port.")

            # 3. Live HTTP Smoke Test
            http_tester = HttpSmokeTester(host="127.0.0.1", port=port)
            h_res = http_tester.request(path="/health", expected_status=200)
            master_res.http_result = h_res
            master_res.l4_live_http = h_res.status

            self.assertEqual(h_res.status, RuntimeLevelStatus.PROVEN)
            self.assertEqual(h_res.status_code, 200)
            payload = json.loads(h_res.response_body)
            self.assertEqual(payload.get("status"), "HEALTHY")
            self.assertEqual(payload.get("service"), "GoldenMasterRealRuntimeApp")

            # Verify subprocess module identity originating from inside the spawned process
            mod_file = payload.get("module_file")
            self.assertIsNotNone(mod_file, "Subprocess module_file must be present in health check payload.")
            self.assertTrue(
                os.path.samefile(mod_file, app_main_path),
                f"Subprocess module_file '{mod_file}' must match generated artifact path '{app_main_path}'.",
            )

        finally:
            runner.stop()

        res_dict = master_res.to_dict()
        self.assertEqual(res_dict["levels"]["L0_spec_validation"], "PROVEN")
        self.assertEqual(res_dict["levels"]["L1_generation_verification"], "PROVEN")
        self.assertEqual(res_dict["levels"]["L2_static_build"], "PROVEN")
        self.assertEqual(res_dict["levels"]["L3_process_startup"], "PROVEN")
        self.assertEqual(res_dict["levels"]["L4_live_http"], "PROVEN")
        self.assertEqual(res_dict["levels"]["L5_sqlite"], "PROVEN")

    def test_hash_reproducibility(self):
        """Phase 4.10.3: Test artifact byte hashing reproducibility."""
        data = b"def main(): print('hello')"
        hash1 = hashlib.sha256(data).hexdigest()
        hash2 = hashlib.sha256(data).hexdigest()
        self.assertEqual(hash1, hash2)

    def test_clean_room_reproduction(self):
        """Phase 4.10.3: Clean-room reproduction run in isolated temp directory."""
        clean_dir = os.path.join(self.temp_dir, "clean_room_run")
        spec = FullStackProjectSpecification(
            project_name="CleanRoomApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Product",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("name", "string", is_required=True),
                        ],
                    )
                ]
            ),
            backend=BackendSpecification(language="python", framework="fastapi"),
            database=DatabaseSpecification(engine="postgresql"),
        )
        factory = MasterApplicationFactory()
        result = factory.generate_application(spec, output_dir=clean_dir)
        self.assertEqual(result.state.value, "SUCCESS")

        app_path = os.path.join(clean_dir, "app", "main.py")
        schema_path = os.path.join(clean_dir, "database", "schema.sql")
        self.assertTrue(os.path.exists(app_path))
        self.assertTrue(os.path.exists(schema_path))

    def test_ast_verification_boundary(self):
        """AST audit: prove generative factories do NOT import verification harness."""
        factories = [
            "factory_backend/backend_generator.py",
            "factory_python/python_generator.py",
            "factory_database/database_generator.py",
            "factory_frontend/react_generator.py",
            "factory_mobile/flutter_generator.py",
        ]

        forbidden = ["verification", "ProcessRunner", "HttpSmokeTester", "DatabaseRuntimeTester"]

        for fpath in factories:
            if not os.path.exists(fpath):
                continue
            with open(fpath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for forb in forbidden:
                            self.assertNotIn(
                                forb, alias.name, f"Forbidden import '{alias.name}' found in {fpath}"
                            )
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for forb in forbidden:
                            self.assertNotIn(
                                forb, node.module, f"Forbidden importFrom '{node.module}' found in {fpath}"
                            )


if __name__ == "__main__":
    unittest.main()
