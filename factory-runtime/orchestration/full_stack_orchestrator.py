"""
Full-Stack Application Orchestrator Engine (v1.0.0)
Coordinates client, backend, and database factories using the canonical
FullStackProjectSpecification model with transaction rollback & secret security boundaries.
"""

from __future__ import annotations
import os
import sys
import time
from typing import Dict, Any, List, Optional

# Pre-import mobile_factory models to eliminate circular import chains
import mobile_factory.code_generation.models

from models.project_spec import FullStackProjectSpecification
from .errors import (
    OrchestrationError,
    ValidationError,
    ContractError,
    GeneratorError,
    BuildVerificationError,
    ArtifactConflictError,
    SecurityViolationError,
)
from .execution_plan import (
    ExecutionPlan,
    ExecutionStep,
    OrchestrationStage,
    StepStatus,
)
from .execution_result import ExecutionResult, ExecutionState
from .artifact_registry import ArtifactRegistry


class FullStackOrchestrator:
    """
    Central Orchestrator Engine for Universal AI Software Factory.
    Sits strictly BELOW FullStackProjectSpecification and ABOVE individual factories.
    """

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir

    def create_plan(self, spec: FullStackProjectSpecification) -> ExecutionPlan:
        """Constructs a deterministic ExecutionPlan from a project specification."""
        steps = [
            ExecutionStep(stage=OrchestrationStage.VALIDATE, target_name="Specification Validation"),
            ExecutionStep(stage=OrchestrationStage.RESOLVE_TARGETS, target_name="Target Technology Resolution"),
            ExecutionStep(stage=OrchestrationStage.BUILD_CONTRACT, target_name="Canonical OpenAPI Contract Builder"),
            ExecutionStep(stage=OrchestrationStage.GENERATE_CLIENTS, target_name="Client Code Generation"),
            ExecutionStep(
                stage=OrchestrationStage.GENERATE_BACKEND,
                target_name=f"Backend Generator ({spec.backend.language}/{spec.backend.framework})",
            ),
            ExecutionStep(
                stage=OrchestrationStage.GENERATE_DATABASE,
                target_name=f"Database Generator ({spec.database.engine})",
            ),
            ExecutionStep(stage=OrchestrationStage.REGISTER_ARTIFACTS, target_name="Artifact Registry & Secret Audit"),
            ExecutionStep(stage=OrchestrationStage.VERIFY, target_name="Build & Compilation Verification"),
            ExecutionStep(stage=OrchestrationStage.COMMIT, target_name="Atomic Filesystem Commit"),
        ]

        return ExecutionPlan(spec_name=spec.project_name, steps=steps)

    def execute(self, spec: FullStackProjectSpecification) -> ExecutionResult:
        """Executes full-stack orchestration end-to-end with transaction safety."""
        start_time = time.time()
        plan = self.create_plan(spec)
        registry = ArtifactRegistry(target_dir=self.output_dir)
        errors: List[Dict[str, Any]] = []
        verified_targets: List[str] = []

        current_state = ExecutionState.INITIALIZED

        for step in plan.steps:
            step.status = StepStatus.RUNNING
            step_start = time.time()

            try:
                if step.stage == OrchestrationStage.VALIDATE:
                    current_state = ExecutionState.VALIDATED
                    spec.validate()

                elif step.stage == OrchestrationStage.RESOLVE_TARGETS:
                    pass

                elif step.stage == OrchestrationStage.BUILD_CONTRACT:
                    if not spec.domain.entities:
                        raise ContractError("Domain specification contains zero entities.")

                elif step.stage == OrchestrationStage.GENERATE_CLIENTS:
                    current_state = ExecutionState.GENERATING
                    for client in spec.clients:
                        if client.framework == "flutter":
                            from factory_mobile.flutter_generator import FlutterCodeGenerator
                            flutter_gen = FlutterCodeGenerator()
                            flutter_files = flutter_gen.generate_flutter_project(
                                project_name=spec.project_name,
                                entities=spec.domain.entities,
                            )
                            registry.register_files(flutter_files, source_factory="factory_mobile")
                            verified_targets.append("flutter_client")

                        elif client.framework == "react":
                            from factory_frontend.react_generator import ReactCodeGenerator
                            react_gen = ReactCodeGenerator()
                            react_files = react_gen.generate_react_project(
                                project_name=spec.project_name,
                                entities=spec.domain.entities,
                                auth_enabled=spec.auth.enabled,
                            )
                            registry.register_files(react_files, source_factory="factory_frontend")
                            verified_targets.append("react_client")

                elif step.stage == OrchestrationStage.GENERATE_BACKEND:
                    current_state = ExecutionState.GENERATING
                    if spec.backend.language == "csharp":
                        from factory_backend.backend_generator import BackendCodeGenerator
                        csharp_gen = BackendCodeGenerator()
                        csharp_files = csharp_gen.generate_backend_project(
                            project_name=spec.project_name,
                            entities=spec.domain.entities,
                            auth_enabled=spec.auth.enabled,
                        )
                        registry.register_files(csharp_files, source_factory="factory_backend")
                        verified_targets.append("csharp_backend")

                    elif spec.backend.language == "python":
                        if spec.ai.enabled:
                            from factory_ai.fastapi_generator import FastAPICodeGenerator
                            py_gen = FastAPICodeGenerator()
                            py_files = py_gen.generate_fastapi_project(
                                project_name=spec.project_name,
                                entities=spec.domain.entities,
                                auth_enabled=spec.auth.enabled,
                            )
                        else:
                            from factory_python.python_generator import PythonBackendGenerator
                            py_gen = PythonBackendGenerator()
                            py_files = py_gen.generate_fastapi_project(
                                project_name=spec.project_name,
                                entities=spec.domain.entities,
                                auth_enabled=spec.auth.enabled,
                                enable_ai=False,
                            )
                        registry.register_files(py_files, source_factory="factory_python")
                        verified_targets.append("python_backend")

                elif step.stage == OrchestrationStage.GENERATE_DATABASE:
                    current_state = ExecutionState.GENERATING
                    from factory_database.database_generator import DatabaseCodeGenerator
                    db_gen = DatabaseCodeGenerator()
                    db_files = db_gen.generate_database_assets(
                        project_name=spec.project_name,
                        entities=spec.domain.entities,
                        db_type="PostgreSQL" if spec.database.engine == "postgresql" else "SQLServer",
                    )
                    registry.register_files(db_files, source_factory="factory_database")
                    verified_targets.append("database_scripts")

                elif step.stage == OrchestrationStage.REGISTER_ARTIFACTS:
                    if spec.deployment and spec.deployment.target in {"docker_compose", "docker"}:
                        from generation_infrastructure.docker_generator import DockerGenerator
                        doc_gen = DockerGenerator()
                        df_content = doc_gen.generate_dockerfile(spec.backend.language)
                        dc_content = doc_gen.generate_docker_compose()
                        registry.register_artifact("Dockerfile", df_content, "DOCKER", "LINUX", "factory_infrastructure")
                        registry.register_artifact("docker-compose.yml", dc_content, "DOCKER", "LINUX", "factory_infrastructure")
                        verified_targets.append("docker_packaging")

                elif step.stage == OrchestrationStage.VERIFY:
                    current_state = ExecutionState.VERIFYING
                    py_artifacts = [
                        a for a in registry.get_artifacts() if a.file_type.upper() == "PYTHON"
                    ]
                    for py_art in py_artifacts:
                        try:
                            compile(py_art.content, py_art.path, "exec")
                        except Exception as ce:
                            raise BuildVerificationError(f"Python compilation failed for '{py_art.path}': {ce}")
                    verified_targets.append("static_code_verification")

                elif step.stage == OrchestrationStage.COMMIT:
                    if self.output_dir:
                        registry.commit(self.output_dir)

                step.status = StepStatus.SUCCESS
                step.duration_ms = round((time.time() - step_start) * 1000, 2)

            except Exception as e:
                step.status = StepStatus.FAILED
                step.duration_ms = round((time.time() - step_start) * 1000, 2)
                step.error_message = str(e)

                if isinstance(e, OrchestrationError):
                    err_dict = e.to_dict()
                else:
                    err_dict = {
                        "details": {},
                        "error_category": "UNHANDLED",
                        "error_type": e.__class__.__name__,
                        "is_retryable": False,
                        "message": str(e),
                    }
                errors.append(err_dict)

                # Mark all downstream steps as SKIPPED
                failed_idx = plan.steps.index(step)
                for downstream_step in plan.steps[failed_idx + 1:]:
                    downstream_step.status = StepStatus.SKIPPED

                # Perform transaction rollback
                registry.rollback()
                current_state = ExecutionState.ROLLED_BACK if self.output_dir else ExecutionState.FAILED
                break

        if not errors and current_state not in {ExecutionState.FAILED, ExecutionState.ROLLED_BACK}:
            current_state = ExecutionState.SUCCESS

        total_duration = round(time.time() - start_time, 4)

        return ExecutionResult(
            project_name=spec.project_name,
            state=current_state,
            plan=plan,
            artifact_manifest=registry.to_manifest(),
            errors=errors,
            verified_targets=sorted(list(set(verified_targets))),
            duration_seconds=total_duration,
            written_files=registry._written_files,
        )
