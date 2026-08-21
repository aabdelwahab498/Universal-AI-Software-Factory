import uuid
import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
from models.execution import TaskStatus
from models.workflow_graph import NodePriority, WorkflowNode

@dataclass
class QueueItem:
    item_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    task_id: str = ""
    task_name: str = ""
    assigned_agent: str = "factory-orchestrator-agent"
    priority: int = 50
    dependencies: List[str] = field(default_factory=list)
    state: TaskStatus = TaskStatus.PENDING
    retry_count: int = 0
    timeout: float = 300.0
    execution_stage: int = 0
    payload: Dict[str, Any] = field(default_factory=dict)
    tenant_id: str = "TNT-DEFAULT"
    created_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    @classmethod
    def from_node(cls, node: WorkflowNode, execution_stage: int = 0) -> "QueueItem":
        p_val = node.priority.value if isinstance(node.priority, NodePriority) else int(node.priority)
        return cls(
            task_id=node.id,
            task_name=node.name,
            assigned_agent=node.agent,
            priority=p_val,
            dependencies=list(node.dependencies),
            state=node.status,
            retry_count=0,
            timeout=node.estimated_duration or 300.0,
            execution_stage=execution_stage,
            payload=node.metadata
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "task_id": self.task_id,
            "task_name": self.task_name,
            "assigned_agent": self.assigned_agent,
            "priority": self.priority,
            "dependencies": self.dependencies,
            "state": self.state.value if isinstance(self.state, TaskStatus) else self.state,
            "retry_count": self.retry_count,
            "timeout": self.timeout,
            "execution_stage": self.execution_stage,
            "payload": self.payload,
            "tenant_id": self.tenant_id,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QueueItem":
        s_raw = data.get("state", TaskStatus.PENDING.value)
        try:
            s_enum = TaskStatus(s_raw)
        except ValueError:
            s_enum = TaskStatus.PENDING

        return cls(
            item_id=data.get("item_id", str(uuid.uuid4())),
            task_id=data.get("task_id", ""),
            task_name=data.get("task_name", ""),
            assigned_agent=data.get("assigned_agent", "factory-orchestrator-agent"),
            priority=data.get("priority", 50),
            dependencies=data.get("dependencies", []),
            state=s_enum,
            retry_count=data.get("retry_count", 0),
            timeout=data.get("timeout", 300.0),
            execution_stage=data.get("execution_stage", 0),
            payload=data.get("payload", {}),
            tenant_id=data.get("tenant_id", "TNT-DEFAULT"),
            created_at=data.get("created_at", datetime.datetime.now(datetime.timezone.utc).isoformat())
        )


class ExecutionQueue:
    def __init__(self, queue_id: Optional[str] = None):
        self.queue_id = queue_id or str(uuid.uuid4())
        self._items: List[QueueItem] = []
        self._last_dequeued_tenant: Optional[str] = None

    def enqueue(self, item: QueueItem) -> None:
        self._items.append(item)

    def dequeue(self, fair: bool = True) -> Optional[QueueItem]:
        if not self._items:
            return None
        if not fair:
            return self._items.pop(0)

        return self.dequeue_fair()

    def dequeue_fair(self) -> Optional[QueueItem]:
        if not self._items:
            return None

        # Group items by tenant in order of appearance
        tenants: List[str] = []
        for item in self._items:
            tid = item.tenant_id or "TNT-DEFAULT"
            if tid not in tenants:
                tenants.append(tid)

        if not tenants:
            return self._items.pop(0)

        # Select target tenant via round-robin rotation
        target_tenant = tenants[0]
        if self._last_dequeued_tenant in tenants and len(tenants) > 1:
            idx = tenants.index(self._last_dequeued_tenant)
            target_tenant = tenants[(idx + 1) % len(tenants)]

        # Find the highest priority / oldest item belonging to target_tenant
        best_index = -1
        best_stage = 999999
        best_priority = -999999

        for i, item in enumerate(self._items):
            tid = item.tenant_id or "TNT-DEFAULT"
            if tid == target_tenant:
                p_val = item.priority.value if isinstance(item.priority, NodePriority) else int(item.priority)
                # Prioritize lower execution_stage, higher priority, earlier insertion
                if item.execution_stage < best_stage or (item.execution_stage == best_stage and p_val > best_priority):
                    best_index = i
                    best_stage = item.execution_stage
                    best_priority = p_val

        if best_index != -1:
            item = self._items.pop(best_index)
            self._last_dequeued_tenant = item.tenant_id
            return item

        # Fallback to FIFO if candidate search produced no index
        item = self._items.pop(0)
        self._last_dequeued_tenant = item.tenant_id
        return item

    def dequeue_for_tenant(self, tenant_id: str) -> Optional[QueueItem]:
        tid_target = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        for i, item in enumerate(self._items):
            tid = item.tenant_id or "TNT-DEFAULT"
            if tid == tid_target:
                popped = self._items.pop(i)
                self._last_dequeued_tenant = popped.tenant_id
                return popped
        return None

    def get_items_for_tenant(self, tenant_id: str) -> List[QueueItem]:
        tid_target = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        return [item for item in self._items if (item.tenant_id or "TNT-DEFAULT") == tid_target]

    def peek_for_tenant(self, tenant_id: str) -> Optional[QueueItem]:
        tid_target = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        for item in self._items:
            if (item.tenant_id or "TNT-DEFAULT") == tid_target:
                return item
        return None

    def peek(self) -> Optional[QueueItem]:
        if self._items:
            return self._items[0]
        return None

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def size(self) -> int:
        return len(self._items)

    def get_items(self) -> List[QueueItem]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()
        self._last_dequeued_tenant = None

    def sort_by_priority(self) -> None:
        self._items.sort(key=lambda x: (x.execution_stage, -x.priority))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "queue_id": self.queue_id,
            "size": len(self._items),
            "items": [item.to_dict() for item in self._items]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionQueue":
        eq = cls(queue_id=data.get("queue_id"))
        for item_data in data.get("items", []):
            eq.enqueue(QueueItem.from_dict(item_data))
        return eq
