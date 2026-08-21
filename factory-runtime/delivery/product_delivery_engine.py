"""
Product Delivery Engine (v0.19.1)
Canonical Delivery Pipeline & Artifact Packaging Engine for Universal AI Software Factory
"""

from __future__ import annotations
import ast
import hashlib
import json
import os
import re
import sys
import time
import uuid
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional

import mobile_factory.code_generation.models

from models.project_spec import FullStackProjectSpecification, SECRET_PATTERNS
from project_engine.project_intelligence import ProjectIntelligence
from orchestration.master_factory import MasterApplicationFactory
from orchestration.execution_result import ExecutionResult, ExecutionState
from orchestration.execution_plan import StepStatus


class DeliveryLifecycleState(str, Enum):
    ACCEPTED = "ACCEPTED"
    SPECIFICATION_INVALID = "SPECIFICATION_INVALID"
    UNSUPPORTED_REQUEST = "UNSUPPORTED_REQUEST"
    GENERATING = "GENERATING"
    VALIDATING = "VALIDATING"
    PACKAGING = "PACKAGING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class ProjectDeliveryResult:
    request_id: str
    project_id: str
    project_name: str
    status: DeliveryLifecycleState
    specification: Optional[Dict[str, Any]] = None
    output_directory: str = ""
    written_files: List[str] = field(default_factory=list)
    artifacts: List[Dict[str, Any]] = field(default_factory=list)
    validation_results: Dict[str, Any] = field(default_factory=dict)
    security_results: Dict[str, Any] = field(default_factory=dict)
    packaging_status: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["status"] = self.status.value if isinstance(self.status, DeliveryLifecycleState) else str(self.status)
        return d


class ProductDeliveryEngine:
    """
    Master product delivery engine converting natural-language prompts
    into validated, secret-audited, machine-manifested project deliverables.
    """

    def __init__(self, factory_version: str = "0.19.1"):
        self.factory_version = factory_version
        self.project_intelligence = ProjectIntelligence()
        self.master_factory = MasterApplicationFactory()

    def generate_project_from_brief(
        self,
        prompt: str,
        project_name: Optional[str] = None,
        output_dir: Optional[str] = None
    ) -> ProjectDeliveryResult:
        request_id = f"req-{uuid.uuid4().hex[:12]}"

        # 1. Input Secret Audit (Fail closed if raw secrets in prompt)
        for pattern in SECRET_PATTERNS:
            if pattern.search(prompt):
                return ProjectDeliveryResult(
                    request_id=request_id,
                    project_id=f"proj-secret-violation",
                    project_name=project_name or "RejectedProject",
                    status=DeliveryLifecycleState.FAILED,
                    errors=["Forbidden raw secret pattern detected in input prompt brief."],
                    security_results={"secret_scan": "FAILED", "reason": "Input prompt contained raw secrets"}
                )

        # 2. Intent Translation & Specification Generation
        try:
            intent_res = self.project_intelligence.create_spec_from_brief(prompt, project_name=project_name)
            if not intent_res.is_valid or not intent_res.spec:
                return ProjectDeliveryResult(
                    request_id=request_id,
                    project_id="proj-invalid-spec",
                    project_name=project_name or "InvalidSpecProject",
                    status=DeliveryLifecycleState.SPECIFICATION_INVALID,
                    errors=["Failed to derive valid project specification from prompt brief."]
                )
            spec = intent_res.spec
        except ValueError as ve:
            err_msg = str(ve)
            status = (
                DeliveryLifecycleState.UNSUPPORTED_REQUEST
                if "Unsupported technology" in err_msg
                else DeliveryLifecycleState.SPECIFICATION_INVALID
            )
            return ProjectDeliveryResult(
                request_id=request_id,
                project_id="proj-rejected",
                project_name=project_name or "RejectedProject",
                status=status,
                errors=[err_msg]
            )

        project_id = f"proj-{uuid.uuid4().hex[:8]}"
        project_name_final = spec.project_name

        if not output_dir:
            output_dir = os.path.abspath(os.path.join(".", "output", project_name_final))

        # 3. Master Factory Execution
        exec_res: ExecutionResult = self.master_factory.generate_application(spec, output_dir=output_dir)

        if exec_res.state != ExecutionState.SUCCESS:
            return ProjectDeliveryResult(
                request_id=request_id,
                project_id=project_id,
                project_name=project_name_final,
                status=DeliveryLifecycleState.FAILED,
                specification=spec.to_dict(),
                output_directory=output_dir,
                errors=exec_res.errors
            )

        # 4. Quality Gate: AST Syntax Compilation Check
        ast_errors = []
        py_files = list(Path(output_dir).rglob("*.py"))
        for py_file in py_files:
            try:
                compile(py_file.read_text(encoding="utf-8"), str(py_file), "exec")
            except Exception as ce:
                ast_errors.append(f"AST error in {py_file.name}: {ce}")

        if ast_errors:
            return ProjectDeliveryResult(
                request_id=request_id,
                project_id=project_id,
                project_name=project_name_final,
                status=DeliveryLifecycleState.FAILED,
                specification=spec.to_dict(),
                output_directory=output_dir,
                errors=ast_errors,
                validation_results={"ast_check": "FAILED", "errors": ast_errors}
            )

        # 5. Security Gate: Secret Scan on Output Directory
        secret_violations = []
        for root, _, files in os.walk(output_dir):
            for f in files:
                fpath = os.path.join(root, f)
                try:
                    content = Path(fpath).read_text(encoding="utf-8", errors="ignore")
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(f"Secret leak detected in {f}")
                except Exception:
                    pass

        if secret_violations:
            return ProjectDeliveryResult(
                request_id=request_id,
                project_id=project_id,
                project_name=project_name_final,
                status=DeliveryLifecycleState.FAILED,
                specification=spec.to_dict(),
                output_directory=output_dir,
                errors=secret_violations,
                security_results={"secret_scan": "FAILED", "violations": secret_violations}
            )

        # 6. Packaging Check
        has_dockerfile = os.path.exists(os.path.join(output_dir, "Dockerfile"))
        has_compose = os.path.exists(os.path.join(output_dir, "docker-compose.yml"))
        pkg_status_str = "PACKAGING_PROVEN" if (has_dockerfile and has_compose) else "PACKAGING_PARTIAL"

        # 7. Machine-Readable Artifact Manifest Creation (manifest.json)
        spec_hash = hashlib.sha256(json.dumps(spec.to_dict(), sort_keys=True).encode("utf-8")).hexdigest()

        artifact_list = []
        for rel_path in exec_res.written_files:
            full_p = os.path.join(output_dir, rel_path)
            lines = 0
            if os.path.exists(full_p):
                try:
                    lines = len(Path(full_p).read_text(encoding="utf-8", errors="ignore").splitlines())
                except Exception:
                    pass
            artifact_list.append({
                "path": rel_path,
                "lines": lines,
                "type": self._infer_artifact_type(rel_path)
            })

        machine_manifest = {
            "project_id": project_id,
            "project_name": project_name_final,
            "factory_version": self.factory_version,
            "generation_timestamp": time.time(),
            "specification_hash": spec_hash,
            "artifact_count": len(artifact_list),
            "artifacts": artifact_list,
            "validation_results": {
                "ast_check": "PASSED",
                "spec_validation": "PASSED"
            },
            "security_scan_result": "PASSED",
            "packaging_result": {
                "status": pkg_status_str,
                "docker_runtime": "DOCKER_RUNTIME_UNVERIFIED"
            }
        }

        manifest_path = os.path.join(output_dir, "manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as mf:
            json.dump(machine_manifest, mf, indent=2)

        return ProjectDeliveryResult(
            request_id=request_id,
            project_id=project_id,
            project_name=project_name_final,
            status=DeliveryLifecycleState.COMPLETED,
            specification=spec.to_dict(),
            output_directory=output_dir,
            written_files=exec_res.written_files,
            artifacts=artifact_list,
            validation_results={"ast_check": "PASSED", "spec_validation": "PASSED"},
            security_results={"secret_scan": "PASSED", "secrets_detected": 0},
            packaging_status={"status": pkg_status_str, "docker_runtime": "DOCKER_RUNTIME_UNVERIFIED"}
        )

    def _infer_artifact_type(self, path: str) -> str:
        if path.endswith(".py"):
            return "PYTHON"
        elif path.endswith(".ts") or path.endswith(".tsx"):
            return "TYPESCRIPT"
        elif path.endswith(".sql"):
            return "SQL"
        elif path.endswith(".json"):
            return "JSON"
        elif "Dockerfile" in path or "docker-compose" in path:
            return "DOCKER"
        return "CONFIG"
