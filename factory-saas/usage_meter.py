"""
Usage Meter (v0.17.0)
Telemetry usage tracker for AI tokens, provider calls, execution time, storage, agent executions,
and workflow runs.
"""

from typing import Dict, Any, List, Optional
import time


class UsageMeter:
    """
    Measures resource consumption and generates usage breakdown telemetry.
    """

    def __init__(self):
        self.usage_records: Dict[str, Dict[str, float]] = {}

    def record_usage(
        self,
        tenant_id: str,
        ai_tokens: int = 0,
        provider_calls: int = 0,
        execution_seconds: float = 0.0,
        storage_bytes: int = 0,
        agent_executions: int = 0,
        workflow_runs: int = 0
    ) -> Dict[str, float]:
        """Records consumption metrics for a tenant."""
        if tenant_id not in self.usage_records:
            self.usage_records[tenant_id] = {
                "ai_tokens": 0.0,
                "provider_calls": 0.0,
                "execution_seconds": 0.0,
                "storage_bytes": 0.0,
                "agent_executions": 0.0,
                "workflow_runs": 0.0
            }

        rec = self.usage_records[tenant_id]
        rec["ai_tokens"] += float(ai_tokens)
        rec["provider_calls"] += float(provider_calls)
        rec["execution_seconds"] += float(execution_seconds)
        rec["storage_bytes"] += float(storage_bytes)
        rec["agent_executions"] += float(agent_executions)
        rec["workflow_runs"] += float(workflow_runs)
        return rec

    def get_tenant_usage(self, tenant_id: str) -> Dict[str, float]:
        """Retrieves usage metrics for a tenant."""
        return self.usage_records.get(tenant_id, {
            "ai_tokens": 0.0,
            "provider_calls": 0.0,
            "execution_seconds": 0.0,
            "storage_bytes": 0.0,
            "agent_executions": 0.0,
            "workflow_runs": 0.0
        })
