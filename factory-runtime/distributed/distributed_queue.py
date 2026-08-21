"""
Distributed Queue (v0.15.0)
Persistent task queue supporting priority scheduling, delayed execution, retries,
and Dead Letter Queue (DLQ) containment.
"""

import time
import uuid
import heapq
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass(order=True)
class QueueItem:
    priority: int
    scheduled_time: float
    item_id: str = field(compare=False)
    payload: Dict[str, Any] = field(compare=False)
    retries: int = field(default=0, compare=False)
    max_retries: int = field(default=3, compare=False)


class DistributedQueue:
    """
    Priority and delay aware distributed task queue with Dead Letter Queue (DLQ).
    """

    def __init__(self, max_dlq_size: int = 1000):
        self._heap: List[QueueItem] = []
        self._dlq: List[QueueItem] = []
        self.max_dlq_size: int = max_dlq_size

    def enqueue(
        self,
        payload: Dict[str, Any],
        priority: int = 5,
        delay_sec: float = 0.0,
        max_retries: int = 3
    ) -> str:
        """Enqueues a new item into the priority queue."""
        item_id = f"QITEM-{uuid.uuid4().hex[:6].upper()}"
        scheduled_time = time.time() + delay_sec
        # Min-heap orders by priority (lower number = higher priority) then scheduled_time
        item = QueueItem(
            priority=priority,
            scheduled_time=scheduled_time,
            item_id=item_id,
            payload=payload,
            retries=0,
            max_retries=max_retries
        )
        heapq.heappush(self._heap, item)
        return item_id

    def dequeue(self) -> Optional[QueueItem]:
        """Dequeues the highest priority ready item."""
        now = time.time()
        temp_buffer = []

        while self._heap:
            item = heapq.heappop(self._heap)
            if item.scheduled_time <= now:
                # Re-push deferred items back into heap
                for deferred in temp_buffer:
                    heapq.heappush(self._heap, deferred)
                return item
            else:
                temp_buffer.append(item)

        for deferred in temp_buffer:
            heapq.heappush(self._heap, deferred)
        return None

    def requeue_failed(self, item: QueueItem, reason: str = "Execution failed") -> bool:
        """Requeues a failed task item or moves it to the Dead Letter Queue (DLQ)."""
        item.retries += 1
        if item.retries > item.max_retries:
            self._dlq.append(item)
            if len(self._dlq) > self.max_dlq_size:
                self._dlq.pop(0)
            return False
        else:
            item.scheduled_time = time.time() + (item.retries * 2.0)  # Exponential backoff
            heapq.heappush(self._heap, item)
            return True

    def get_queue_depth(self) -> int:
        """Returns total ready and pending items count."""
        return len(self._heap)

    def get_dlq_depth(self) -> int:
        """Returns Dead Letter Queue items count."""
        return len(self._dlq)

    def list_dlq_items(self) -> List[Dict[str, Any]]:
        """Lists all dead letter queue items."""
        return [
            {
                "item_id": item.item_id,
                "payload": item.payload,
                "retries": item.retries,
                "priority": item.priority
            }
            for item in self._dlq
        ]
