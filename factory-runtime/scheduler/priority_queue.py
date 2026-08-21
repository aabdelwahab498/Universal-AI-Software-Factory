import heapq
from dataclasses import dataclass, field
from typing import List, Optional, Any
from models.workflow_graph import WorkflowNode, NodePriority

@dataclass(order=True)
class PrioritizedTask:
    priority_score: int
    task_id: str = field(compare=False)
    node: WorkflowNode = field(compare=False)

class PriorityTaskQueue:
    def __init__(self):
        self._heap: List[PrioritizedTask] = []

    def push(self, node: WorkflowNode, priority_override: Optional[int] = None) -> None:
        p_val = priority_override if priority_override is not None else (
            node.priority.value if isinstance(node.priority, NodePriority) else int(node.priority)
        )
        # Min-heap in Python; negate priority_score so highest priority pops first
        entry = PrioritizedTask(priority_score=-p_val, task_id=node.id, node=node)
        heapq.heappush(self._heap, entry)

    def pop(self) -> Optional[WorkflowNode]:
        if self._heap:
            entry = heapq.heappop(self._heap)
            return entry.node
        return None

    def peek(self) -> Optional[WorkflowNode]:
        if self._heap:
            return self._heap[0].node
        return None

    def size(self) -> int:
        return len(self._heap)

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def clear(self) -> None:
        self._heap.clear()
