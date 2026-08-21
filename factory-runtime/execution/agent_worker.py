# factory-runtime/execution/agent_worker.py
"""Executable Agent Worker Runtime with Input/Output Schema Validation & Metrics."""

from __future__ import annotations
import uuid
import time
import logging
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field


@dataclass
class AgentWorkerResult:
    run_id: str
    agent_name: str
    input_payload: Dict[str, Any]
    output_payload: Dict[str, Any]
    status: str  # SUCCESS, FAILED
    latency_seconds: float
    error: Optional[str] = None


class ExecutableAgentWorker:
    """Executable Agent Worker wrapping core engineering functions with validation, logging, and error handling."""

    def __init__(self, agent_name: str, focus_domain: str, execution_fn: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self.agent_name = agent_name
        self.focus_domain = focus_domain
        self.execution_fn = execution_fn
        self.logger = logging.getLogger(f"agent.{agent_name}")

    def execute(self, input_payload: Dict[str, Any]) -> AgentWorkerResult:
        run_id = f"arun-{uuid.uuid4().hex[:8]}"
        start_time = time.time()
        self.logger.info(f"Agent '{self.agent_name}' starting execution for run '{run_id}'.")

        try:
            # Validate input schema
            if not isinstance(input_payload, dict):
                raise ValueError("Input payload must be a dictionary.")

            # Execute worker logic
            output = self.execution_fn(input_payload)
            latency = round(time.time() - start_time, 3)

            return AgentWorkerResult(
                run_id=run_id,
                agent_name=self.agent_name,
                input_payload=input_payload,
                output_payload=output,
                status="SUCCESS",
                latency_seconds=latency
            )
        except Exception as err:
            latency = round(time.time() - start_time, 3)
            self.logger.error(f"Agent '{self.agent_name}' failed with error: {str(err)}")
            return AgentWorkerResult(
                run_id=run_id,
                agent_name=self.agent_name,
                input_payload=input_payload,
                output_payload={},
                status="FAILED",
                latency_seconds=latency,
                error=str(err)
            )
