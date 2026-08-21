import asyncio
import datetime
from typing import Dict, Any, Optional

class TimeoutManager:
    def __init__(
        self,
        default_task_timeout: float = 300.0,
        default_workflow_timeout: float = 3600.0,
        default_worker_timeout: float = 600.0
    ):
        self.default_task_timeout = default_task_timeout
        self.default_workflow_timeout = default_workflow_timeout
        self.default_worker_timeout = default_worker_timeout
        
        self._start_times: Dict[str, float] = {}

    def start_timer(self, target_id: str) -> None:
        self._start_times[target_id] = asyncio.get_event_loop().time()

    def stop_timer(self, target_id: str) -> float:
        start = self._start_times.pop(target_id, None)
        if start is not None:
            return asyncio.get_event_loop().time() - start
        return 0.0

    def is_timed_out(self, target_id: str, timeout_limit: Optional[float] = None) -> bool:
        start = self._start_times.get(target_id)
        if start is None:
            return False
        limit = timeout_limit if timeout_limit is not None else self.default_task_timeout
        elapsed = asyncio.get_event_loop().time() - start
        return elapsed > limit

    async def run_with_timeout(self, coro, timeout_seconds: Optional[float] = None):
        limit = timeout_seconds if timeout_seconds is not None else self.default_task_timeout
        try:
            return await asyncio.wait_for(coro, timeout=limit)
        except asyncio.TimeoutError:
            raise TimeoutError(f"Operation timed out after {limit} seconds")
