import asyncio
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable

@dataclass
class CoordinationStep:
    step_id: str
    agent_id: str
    action: str
    payload: Dict[str, Any] = field(default_factory=dict)

class AgentCoordinator:
    """
    Orchestrates multi-agent execution steps in sequential or parallel order.
    """
    async def run_sequential_pipeline(
        self,
        steps: List[CoordinationStep],
        step_executor: Callable[[CoordinationStep], Any]
    ) -> List[Dict[str, Any]]:
        results = []
        for step in steps:
            res = await step_executor(step)
            results.append({"step_id": step.step_id, "agent_id": step.agent_id, "result": res})
        return results

    async def run_parallel_pipeline(
        self,
        steps: List[CoordinationStep],
        step_executor: Callable[[CoordinationStep], Any]
    ) -> List[Dict[str, Any]]:
        tasks = [step_executor(s) for s in steps]
        raw_res = await asyncio.gather(*tasks, return_exceptions=True)
        results = []
        for s, r in zip(steps, raw_res):
            results.append({"step_id": s.step_id, "agent_id": s.agent_id, "result": r})
        return results
