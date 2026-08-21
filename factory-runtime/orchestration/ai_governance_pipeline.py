"""
AI Governance Pipeline Engine (v0.19.1 Step 4.3).
Integrates TaskStateMachine, GovernanceApprovalEngine, ExecutionQueue,
SecurityHardeningEngine, ProviderRouter, and AIOutputValidator.
Enforces the critical invariant: NO APPROVAL -> NO EXECUTION.
"""

from __future__ import annotations
import time
import uuid
from typing import Dict, Any, List, Optional

from models.execution import Task, TaskStatus, TaskStateMachine
from queue.execution_queue import ExecutionQueue, QueueItem
from hardening.security_hardening import SecurityHardeningEngine
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator, AIExecutionResult
from .approval_gates import GovernanceApprovalEngine, ApprovalGateType, ApprovalStatus, ApprovalGateCheckpoint
from providers.tenant_resource_governance import TenantResourceGovernance
from providers.tenant_sla_policy import TenantSLARegistry
from providers.tenant_finops import TenantFinOpsEngine
from providers.tenant_observability import TenantObservabilityEngine, EventSeverity, CorrelationContext


class AIGovernancePipelineEngine:
    """
    Unified AI execution governance engine connecting TaskStateMachine,
    ApprovalGates, ExecutionQueue, ProviderRouter, AIOutputValidator,
    TenantResourceGovernance, and SecurityHardeningEngine.
    """

    def __init__(
        self,
        approval_engine: Optional[GovernanceApprovalEngine] = None,
        queue: Optional[ExecutionQueue] = None,
        security_engine: Optional[SecurityHardeningEngine] = None,
        provider_router: Optional[ProviderRouter] = None,
        output_validator: Optional[AIOutputValidator] = None
    ) -> None:
        self.approval_engine = approval_engine or GovernanceApprovalEngine()
        self.queue = queue or ExecutionQueue()
        self.security_engine = security_engine or SecurityHardeningEngine()
        self.provider_router = provider_router or ProviderRouter()
        self.output_validator = output_validator or AIOutputValidator()
        self.resource_governance = TenantResourceGovernance.get_instance()

        self.tasks: Dict[str, Task] = {}
        self.gate_to_task: Dict[str, str] = {}

    def submit_task(
        self,
        task: Task,
        project_id: str = "global",
        approval_required: bool = True,
        tenant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Submit a task to the pipeline.
        If approval is required, transition to AWAITING_APPROVAL and create a gate.
        Task WILL NOT enter queue until explicit approval is granted.
        """
        if tenant_id is not None:
            if task.tenant_id == "TNT-DEFAULT":
                task.tenant_id = tenant_id
            elif task.tenant_id != tenant_id:
                raise ValueError(f"Task tenant_id '{task.tenant_id}' conflicts with submission tenant_id '{tenant_id}'")

        if task.tenant_id in ("TNT-MISSING", "TNT-REJECTED", "TNT-INVALID"):
            raise ValueError(f"Task submission rejected due to invalid tenant_id '{task.tenant_id}'")

        provider_id = task.payload.get("provider", "openai") if isinstance(task.payload, dict) else "openai"
        obs = TenantObservabilityEngine.get_instance()
        ctx = CorrelationContext(task_id=task.id, tenant_id=task.tenant_id, provider_id=provider_id)

        # SLA Policy Resolution
        sla_policy = TenantSLARegistry.get_instance().get_tenant_sla(task.tenant_id)
        task_timeout = task.payload.get("timeout") if isinstance(task.payload, dict) else None
        if task_timeout is not None and task_timeout > sla_policy.max_execution_timeout:
            kw_to = {"output_text": f"Task timeout {task_timeout}s exceeds SLA limit {sla_policy.max_execution_timeout}s for tier {sla_policy.tier.value}"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_to["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="sla_timeout_exceeded",
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_to
            )
            obs.record_event(task.tenant_id, "SLA_TIMEOUT_EXCEEDED", EventSeverity.ERROR, {"status": "DENIED", "timeout": task_timeout}, context=ctx)
            raise ValueError(f"SLA_TIMEOUT: Task timeout {task_timeout}s exceeds SLA policy limit {sla_policy.max_execution_timeout}s for tenant '{task.tenant_id}' under {sla_policy.tier.value} tier.")

        # FinOps Pre-Execution Budget & Policy Evaluation
        finops_engine = TenantFinOpsEngine.get_instance()
        provider_id = task.payload.get("provider", "openai") if isinstance(task.payload, dict) else "openai"
        model_id = task.payload.get("model", "default-model") if isinstance(task.payload, dict) else "default-model"
        fin_ok, fin_decision = finops_engine.check_pre_execution_budget(task.tenant_id, provider_id, model_id)
        if not fin_ok:
            kw_fin = {"output_text": f"FinOps policy rejection '{fin_decision.value}' for tenant '{task.tenant_id}'"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_fin["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action=fin_decision.value.lower(),
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_fin
            )
            obs.record_event(task.tenant_id, f"FINOPS_{fin_decision.value}", EventSeverity.ERROR, {"status": "DENIED", "provider": provider_id, "model": model_id}, context=ctx)
            raise ValueError(f"{fin_decision.value}: FinOps policy rejection for tenant '{task.tenant_id}' on provider '{provider_id}' / model '{model_id}'.")

        # 1. Rate limit check
        rate_ok, rate_code = self.resource_governance.consume_request(task.tenant_id)
        if not rate_ok:
            kw_rate = {"output_text": f"Request rate limit exceeded for tenant '{task.tenant_id}'"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_rate["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="rate_limited",
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_rate
            )
            obs.record_event(task.tenant_id, "RATE_LIMITED", EventSeverity.WARNING, {"status": "DENIED", "code": rate_code}, context=ctx)
            raise ValueError(f"{rate_code}: Request rate limit exceeded for tenant '{task.tenant_id}'")

        # 2. Execution quota & concurrency reservation check
        res_ok, res_code = self.resource_governance.reserve_execution(task.tenant_id)
        if not res_ok:
            kw_res = {"output_text": f"Execution quota or concurrency limit exceeded for tenant '{task.tenant_id}': {res_code}"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_res["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action=res_code.lower(),
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_res
            )
            obs.record_event(task.tenant_id, f"RESOURCE_{res_code}", EventSeverity.WARNING, {"status": "DENIED", "code": res_code}, context=ctx)
            raise ValueError(f"{res_code}: Execution quota or concurrency limit exceeded for tenant '{task.tenant_id}'")

        self.tasks[task.id] = task

        if approval_required:
            TaskStateMachine.validate_transition(task.status, TaskStatus.AWAITING_APPROVAL)
            task.status = TaskStatus.AWAITING_APPROVAL

            chk = self.approval_engine.create_gate(
                project_id=project_id,
                gate_type=ApprovalGateType.AI_EXECUTION,
                title=f"AI Execution Gate: {task.name or task.id}",
                description=f"Governance checkpoint required for task '{task.id}'",
                tenant_id=task.tenant_id
            )
            self.gate_to_task[chk.gate_id] = task.id

            kwargs_audit = {"output_text": f"Gate {chk.gate_id} created for task {task.id}"}
            if task.tenant_id != "TNT-DEFAULT":
                kwargs_audit["tenant_id"] = task.tenant_id

            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="approval_required",
                resource=f"task/{task.id}",
                status="DENIED",
                **kwargs_audit
            )

            return {
                "task_id": task.id,
                "status": task.status.value,
                "gate_id": chk.gate_id,
                "queued": False,
                "tenant_id": task.tenant_id,
                "sla_tier": sla_policy.tier.value
            }
        else:
            TaskStateMachine.validate_transition(task.status, TaskStatus.QUEUED)
            task.status = TaskStatus.QUEUED
            task_priority = task.payload.get("priority", 50) if isinstance(task.payload, dict) else 50
            effective_priority = task_priority + sla_policy.queue_priority_boost
            q_payload = {**task.payload, "sla_tier": sla_policy.tier.value, "policy_version": sla_policy.policy_version}
            q_item = QueueItem(
                task_id=task.id,
                task_name=task.name,
                assigned_agent=task.agent,
                priority=effective_priority,
                payload=q_payload,
                tenant_id=task.tenant_id
            )
            self.queue.enqueue(q_item)

            kwargs_audit = {"output_text": f"Task {task.id} queued directly without gate"}
            if task.tenant_id != "TNT-DEFAULT":
                kwargs_audit["tenant_id"] = task.tenant_id

            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="execution_queued",
                resource=f"task/{task.id}",
                status="ALLOWED",
                **kwargs_audit
            )

            return {
                "task_id": task.id,
                "status": task.status.value,
                "gate_id": None,
                "queued": True,
                "tenant_id": task.tenant_id,
                "sla_tier": sla_policy.tier.value
            }

    def process_approval_decision(
        self,
        gate_id: str,
        approved: bool,
        approver: str = "Founder",
        feedback_notes: Optional[str] = None,
        tenant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process approval decision for a gate.
        If approved: AWAITING_APPROVAL -> APPROVED -> QUEUED (enqueued).
        If rejected: AWAITING_APPROVAL -> REJECTED (never enqueued).
        """
        task_id = self.gate_to_task.get(gate_id)
        if not task_id or task_id not in self.tasks:
            raise KeyError(f"No task bound to approval gate '{gate_id}'")

        task = self.tasks[task_id]
        effective_tenant = tenant_id if tenant_id is not None else task.tenant_id

        if approved and task.status in (TaskStatus.APPROVED, TaskStatus.QUEUED):
            return {
                "task_id": task.id,
                "gate_id": gate_id,
                "status": task.status.value,
                "queued": True,
                "tenant_id": task.tenant_id
            }

        if not approved and task.status == TaskStatus.REJECTED:
            return {
                "task_id": task.id,
                "gate_id": gate_id,
                "status": task.status.value,
                "queued": False,
                "tenant_id": task.tenant_id
            }

        chk = self.approval_engine.submit_decision(
            gate_id=gate_id,
            approved=approved,
            approver=approver,
            feedback_notes=feedback_notes,
            tenant_id=effective_tenant
        )

        if approved:
            TaskStateMachine.validate_transition(task.status, TaskStatus.APPROVED)
            task.status = TaskStatus.APPROVED

            TaskStateMachine.validate_transition(task.status, TaskStatus.QUEUED)
            task.status = TaskStatus.QUEUED

            sla_policy = TenantSLARegistry.get_instance().get_tenant_sla(task.tenant_id)
            task_priority = task.payload.get("priority", 50) if isinstance(task.payload, dict) else 50
            effective_priority = task_priority + sla_policy.queue_priority_boost
            q_payload = {**task.payload, "sla_tier": sla_policy.tier.value, "policy_version": sla_policy.policy_version}
            q_item = QueueItem(
                task_id=task.id,
                task_name=task.name,
                assigned_agent=task.agent,
                priority=effective_priority,
                payload=q_payload,
                tenant_id=task.tenant_id
            )
            self.queue.enqueue(q_item)

            kw1 = {"output_text": f"Gate {gate_id} approved by {approver}"}
            if task.tenant_id != "TNT-DEFAULT":
                kw1["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="approval_granted",
                resource=f"task/{task.id}",
                status="ALLOWED",
                **kw1
            )

            kw2 = {"output_text": f"Task {task.id} enqueued after approval"}
            if task.tenant_id != "TNT-DEFAULT":
                kw2["tenant_id"] = task.tenant_id
            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="execution_queued",
                resource=f"task/{task.id}",
                status="ALLOWED",
                **kw2
            )

            return {
                "task_id": task.id,
                "gate_id": gate_id,
                "status": task.status.value,
                "queued": True,
                "tenant_id": task.tenant_id
            }
        else:
            TaskStateMachine.validate_transition(task.status, TaskStatus.REJECTED)
            task.status = TaskStatus.REJECTED

            # Release concurrency reservation on rejection
            self.resource_governance.release_execution(task.tenant_id)

            kw_rej = {"output_text": f"Gate {gate_id} rejected by {approver}: {feedback_notes or ''}"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_rej["tenant_id"] = task.tenant_id

            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="approval_rejected",
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_rej
            )

            return {
                "task_id": task.id,
                "gate_id": gate_id,
                "status": task.status.value,
                "queued": False,
                "tenant_id": task.tenant_id
            }

    async def execute_next_task(self, mode: str = "mock") -> Optional[Dict[str, Any]]:
        """
        Execute next queued task through ProviderRouter & AIOutputValidator.
        Tasks are dequeued, transitioned to RUNNING, invoked, validated, and finalized.
        Concurrency reservations are ALWAYS released upon completion or failure.
        """
        q_item = self.queue.dequeue()
        if not q_item:
            return None

        if q_item.tenant_id in ("TNT-MISSING", "TNT-REJECTED", "TNT-INVALID") or not q_item.tenant_id:
            raise ValueError(f"Worker cannot execute task '{q_item.task_id}' without valid tenant_id.")

        task = self.tasks.get(q_item.task_id)
        if not task:
            task = Task(
                id=q_item.task_id,
                name=q_item.task_name,
                agent=q_item.assigned_agent,
                payload=q_item.payload,
                tenant_id=q_item.tenant_id
            )
            self.tasks[task.id] = task

        if task.tenant_id != q_item.tenant_id:
            raise ValueError(
                f"Cross-tenant execution attempt rejected: task tenant '{task.tenant_id}' vs queue tenant '{q_item.tenant_id}'"
            )

        TaskStateMachine.validate_transition(task.status, TaskStatus.RUNNING)
        task.status = TaskStatus.RUNNING

        kw_start = {"output_text": f"Task {task.id} execution started in mode '{mode}'"}
        if task.tenant_id != "TNT-DEFAULT":
            kw_start["tenant_id"] = task.tenant_id

        self.security_engine.log_audit_event(
            agent_id=task.agent,
            agent_role=task.agent,
            action="execution_started",
            resource=f"task/{task.id}",
            status="ALLOWED",
            **kw_start
        )

        prompt = task.payload.get("prompt") or task.name or f"Execute task {task.id}"
        provider_id = task.payload.get("provider")

        try:
            raw_response = await self.provider_router.invoke_provider(
                prompt=prompt,
                provider_id=provider_id if provider_id != "mock" else None,
                mode=mode,
                tenant_id=task.tenant_id
            )

            # Record reliable resource usage
            usage = raw_response.get("usage", {})
            usage_avail = raw_response.get("usage_available", True)
            in_tok = usage.get("input_tokens", 0) if usage_avail else 0
            out_tok = usage.get("output_tokens", 0) if usage_avail else 0
            cost = usage.get("estimated_cost_usd", 0.0)
            self.resource_governance.record_usage(
                task.tenant_id,
                raw_response.get("provider_id", "unknown"),
                input_tokens=in_tok,
                output_tokens=out_tok,
                estimated_cost=cost
            )

            # Reconcile FinOps usage and cost attribution
            finops_engine = TenantFinOpsEngine.get_instance()
            finops_rec = finops_engine.reconcile_post_execution_cost(
                tenant_id=task.tenant_id,
                execution_id=task.id,
                provider_id=raw_response.get("provider_id", provider_id or "unknown"),
                model_id=raw_response.get("model", task.payload.get("model", "default-model")),
                input_tokens=in_tok,
                output_tokens=out_tok,
                usage_available=usage_avail
            )

            exec_res = self.output_validator.validate_payload(raw_response, task_id=task.id)
            task.result = exec_res.to_dict()

            obs = TenantObservabilityEngine.get_instance()
            ctx = CorrelationContext(execution_id=task.id, task_id=task.id, tenant_id=task.tenant_id, provider_id=raw_response.get("provider_id", provider_id or "unknown"))

            if exec_res.status == "SUCCESS":
                TaskStateMachine.validate_transition(task.status, TaskStatus.COMPLETED)
                task.status = TaskStatus.COMPLETED

                kw_comp = {
                    "output_text": f"Task {task.id} completed successfully"
                }
                if task.tenant_id != "TNT-DEFAULT":
                    kw_comp["tenant_id"] = task.tenant_id

                self.security_engine.log_audit_event(
                    agent_id=task.agent,
                    agent_role=task.agent,
                    action="execution_completed",
                    resource=f"task/{task.id}",
                    status="ALLOWED",
                    **kw_comp
                )
                obs.record_event(task.tenant_id, "EXECUTION_COMPLETED", EventSeverity.INFO, {"status": "ALLOWED", "exec_status": exec_res.status}, context=ctx)
            else:
                TaskStateMachine.validate_transition(task.status, TaskStatus.FAILED)
                task.status = TaskStatus.FAILED

                kw_fail = {"output_text": f"Task {task.id} failed with status {exec_res.status}: {exec_res.error or ''}"}
                if task.tenant_id != "TNT-DEFAULT":
                    kw_fail["tenant_id"] = task.tenant_id

                self.security_engine.log_audit_event(
                    agent_id=task.agent,
                    agent_role=task.agent,
                    action="execution_failed",
                    resource=f"task/{task.id}",
                    status="DENIED",
                    **kw_fail
                )
                obs.record_event(task.tenant_id, "EXECUTION_FAILED", EventSeverity.ERROR, {"status": "DENIED", "exec_status": exec_res.status, "error": exec_res.error or ""}, context=ctx)

            return task.to_dict()

        except Exception as ex:
            TaskStateMachine.validate_transition(task.status, TaskStatus.FAILED)
            task.status = TaskStatus.FAILED
            task.result = {"task_id": task.id, "status": "FAILED", "error": str(ex)}

            kw_ex = {"output_text": f"Task {task.id} exception: {str(ex)}"}
            if task.tenant_id != "TNT-DEFAULT":
                kw_ex["tenant_id"] = task.tenant_id

            self.security_engine.log_audit_event(
                agent_id=task.agent,
                agent_role=task.agent,
                action="execution_failed",
                resource=f"task/{task.id}",
                status="DENIED",
                **kw_ex
            )
            return task.to_dict()

        finally:
            # ALWAYS release concurrency reservation upon task completion/failure
            self.resource_governance.release_execution(task.tenant_id)

    async def process_all_queued_tasks(self, mode: str = "mock") -> List[Dict[str, Any]]:
        """
        Worker method to process all currently queued tasks sequentially until queue is empty.
        Returns the list of execution result dictionaries.
        """
        results: List[Dict[str, Any]] = []
        while not self.queue.is_empty():
            res = await self.execute_next_task(mode=mode)
            if res:
                results.append(res)
        return results

    async def run_worker_loop(self, mode: str = "mock", max_tasks: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Controlled worker loop executing queued tasks up to max_tasks (or all if max_tasks is None).
        """
        results: List[Dict[str, Any]] = []
        count = 0
        while not self.queue.is_empty():
            if max_tasks is not None and count >= max_tasks:
                break
            res = await self.execute_next_task(mode=mode)
            if res:
                results.append(res)
                count += 1
        return results

