"""
Transformation Execution Engine Facade (v1.0.0)
Orchestrates the safe transformation execution pipeline: Plan -> Pre-check -> Snapshot -> Apply -> Validate -> Commit or Rollback.
"""

from __future__ import annotations
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.planning.models import TransformationPlan
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.generation.generation_engine import DartCodeGenerationEngine
from mobile_factory.analyzers.semantic_analyzer import DartSemanticAnalyzer
from mobile_factory.validation.quality_gate import ValidationGate
from mobile_factory.execution.models import (
    ExecutionResult, FileSnapshot, ExecutionEvent, RollbackResult
)
from mobile_factory.execution.snapshot_manager import WorkspaceSnapshotManager
from mobile_factory.execution.mutation_layer import SafeTransformationWriter
from mobile_factory.execution.rollback_engine import RollbackExecutor
from mobile_factory.execution.audit_system import TransformationAuditLog
from mobile_factory.execution.delivery_builder import DeliveryPackageBuilder


class TransformationExecutor:
    """
    Facade: TransformationExecutor

    Pipeline:
        1. Plan Received & Pre-check
        2. Capture Workspace Snapshot
        3. Apply Changes (Atomic Writes with Checksums)
        4. Re-analyze transformed codebase & execute ValidationGate
        5. Commit (Generate Delivery Package) OR Rollback (Restore Original Files)
    """

    def __init__(
        self,
        generation_engine: Optional[DartCodeGenerationEngine] = None,
        snapshot_manager: Optional[WorkspaceSnapshotManager] = None,
        transformation_writer: Optional[SafeTransformationWriter] = None,
        validation_gate: Optional[ValidationGate] = None,
        semantic_analyzer: Optional[DartSemanticAnalyzer] = None,
        rollback_executor: Optional[RollbackExecutor] = None,
        delivery_builder: Optional[DeliveryPackageBuilder] = None
    ) -> None:
        self.generation_engine = generation_engine or DartCodeGenerationEngine()
        self.snapshot_manager = snapshot_manager or WorkspaceSnapshotManager()
        self.transformation_writer = transformation_writer or SafeTransformationWriter()
        self.validation_gate = validation_gate or ValidationGate()
        self.semantic_analyzer = semantic_analyzer or DartSemanticAnalyzer()
        self.rollback_executor = rollback_executor or RollbackExecutor(self.snapshot_manager)
        self.delivery_builder = delivery_builder or DeliveryPackageBuilder()

    def execute_plan(
        self,
        plan: TransformationPlan,
        before_model: SemanticProjectModel,
        workspace_root: Path,
        context: ExecutionContext
    ) -> ExecutionResult:
        """
        Executes a TransformationPlan across target workspace_root.
        Applies changes safely with atomic writes, validates post-transformation state via ValidationGate,
        and automatically rolls back on compilation or architecture failure.
        """
        audit_log = TransformationAuditLog()
        audit_log.record_event("PLAN_RECEIVED", {"plan_id": plan.plan_id, "action": plan.request.action_kind})

        # 1. Pre-check: Ensure workspace_root exists
        if not workspace_root.exists():
            audit_log.record_event("PRE_CHECK_FAILED", {"reason": f"Path '{workspace_root}' does not exist."})
            return ExecutionResult(status="BLOCKED", plan_id=plan.plan_id, audit_log=audit_log.get_log())

        audit_log.record_event("PRE_CHECK_PASSED", {"workspace": str(workspace_root)})

        # 2. Collect target file paths and capture Workspace Snapshot
        target_files = set()
        for step in plan.steps:
            target_files.update(step.target_files)
        target_file_list = sorted(list(target_files))

        snapshots = self.snapshot_manager.capture_snapshot(workspace_root, target_file_list)
        checkpoint_id = str(uuid.uuid4())
        audit_log.record_event("SNAPSHOT_CAPTURED", {"checkpoint_id": checkpoint_id, "files_count": len(snapshots)})

        # 3. Code Generation (produce GeneratedFile list)
        gen_result = self.generation_engine.generate_code_for_plan(plan, before_model, workspace_root=None, dry_run=True)

        # 4. Apply Changes (Atomic Writes with Checksums)
        try:
            applied_paths = self.transformation_writer.apply_transformation(workspace_root, gen_result.generated_files)
            audit_log.record_event("MUTATION_APPLIED", {"applied_files": applied_paths})
        except Exception as e:
            audit_log.record_event("MUTATION_FAILED", {"error": str(e)})
            rollback_res = self.rollback_executor.execute_rollback(workspace_root, snapshots)
            audit_log.record_event("ROLLED_BACK", {"rollback_success": rollback_res.success, "reason": str(e)})
            return ExecutionResult(status="ROLLED_BACK", plan_id=plan.plan_id, audit_log=audit_log.get_log())

        # 5. Re-analyze transformed codebase & execute ValidationGate
        try:
            after_model = self.semantic_analyzer.analyze_semantic_project(workspace_root, context)
            gate_result = self.validation_gate.evaluate_gate(
                gen_result.generated_files,
                before_model,
                after_model,
                workspace_root=workspace_root
            )
        except Exception as e:
            gate_result = None
            audit_log.record_event("VALIDATION_EXCEPTION", {"error": str(e)})

        # 6. Commit OR Rollback based on ValidationGate
        if gate_result and gate_result.gate_passed:
            audit_log.record_event("VALIDATION_PASSED", {"release_status": gate_result.readiness_report.release_status})
            commit_hash = "commit_" + uuid.uuid4().hex[:8]
            audit_log.record_event("COMMITTED", {"commit_hash": commit_hash})

            delivery_pkg = self.delivery_builder.build_package(
                project_name=plan.project_name,
                plan_id=plan.plan_id,
                applied_files=applied_paths,
                gate_result=gate_result,
                audit_events=audit_log.get_log(),
                rollback_point_id=checkpoint_id
            )

            return ExecutionResult(
                status="COMMITTED",
                plan_id=plan.plan_id,
                commit_hash=commit_hash,
                audit_log=audit_log.get_log(),
                gate_result=gate_result.to_dict(),
                delivery_package=delivery_pkg
            )
        else:
            reason = "ValidationGate BLOCKED release." if gate_result else "Validation execution failed."
            audit_log.record_event("VALIDATION_BLOCKED", {"reason": reason})

            # Execute automatic rollback
            rollback_res = self.rollback_executor.execute_rollback(workspace_root, snapshots)
            audit_log.record_event("ROLLED_BACK", {"rollback_success": rollback_res.success, "restored_files": rollback_res.restored_files})

            return ExecutionResult(
                status="ROLLED_BACK",
                plan_id=plan.plan_id,
                audit_log=audit_log.get_log(),
                gate_result=gate_result.to_dict() if gate_result else {}
            )
