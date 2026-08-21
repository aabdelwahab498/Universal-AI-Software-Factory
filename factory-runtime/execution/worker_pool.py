import asyncio
from typing import List, Dict, Any, Optional
from models.workflow_graph import WorkflowNode
from interfaces.base import BaseAgent
from .worker import Worker, WorkerState
from .execution_result import ExecutionResult

class WorkerPool:
    def __init__(self, size: int = 4):
        self.size = size
        self.workers: List[Worker] = [Worker(worker_id=f"worker_{i+1}") for i in range(size)]
        self._is_active = True

    def get_idle_worker(self) -> Optional[Worker]:
        for w in self.workers:
            if w.state == WorkerState.IDLE:
                return w
        return None

    def get_active_workers_count(self) -> int:
        return sum(1 for w in self.workers if w.state in [WorkerState.ASSIGNED, WorkerState.RUNNING])

    async def execute_task_parallel(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        agent_instance: Optional[BaseAgent] = None
    ) -> ExecutionResult:
        """
        Reserves an idle worker and executes task asynchronously.
        If no worker is currently idle, waits until a worker becomes free.
        """
        while self._is_active:
            worker = self.get_idle_worker()
            if worker:
                try:
                    result = await worker.run_task(node, context, agent_instance)
                    return result
                finally:
                    worker.reset()
            await asyncio.sleep(0.05)

        raise RuntimeError("Worker pool has been shut down.")

    async def execute_batch(
        self,
        nodes: List[WorkflowNode],
        context: Dict[str, Any],
        agents_map: Optional[Dict[str, BaseAgent]] = None
    ) -> List[ExecutionResult]:
        """
        Executes a batch of independent nodes concurrently across workers in the pool.
        """
        agents_map = agents_map or {}
        tasks = []

        for node in nodes:
            agent = agents_map.get(node.agent)
            tasks.append(asyncio.create_task(self.execute_task_parallel(node, context, agent)))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        final_results = []
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                final_results.append(ExecutionResult(
                    task_id=nodes[i].id,
                    agent=nodes[i].agent,
                    status=nodes[i].status,
                    errors=[str(res)]
                ))
            else:
                final_results.append(res)
        return final_results

    def shutdown(self) -> None:
        self._is_active = False
        for w in self.workers:
            w.reset()

    def get_health_status(self) -> Dict[str, Any]:
        return {
            "pool_size": self.size,
            "active_workers": self.get_active_workers_count(),
            "idle_workers": sum(1 for w in self.workers if w.state == WorkerState.IDLE),
            "is_active": self._is_active,
            "workers": [w.to_dict() for w in self.workers]
        }
