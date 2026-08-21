from typing import Dict, Any, List, Set, Callable, Optional
from .agent_message import AgentMessage

class AgentMessageBus:
    """
    Independent Agent Message Bus for direct peer-to-peer agent messaging, queueing, broadcast, and dead-letter handling.
    Completely decoupled from the core system EventBus.
    """
    def __init__(self):
        self._subscribers: Dict[str, Set[Callable[[AgentMessage], None]]] = {}
        self._message_history: List[AgentMessage] = []
        self._pending_queues: Dict[str, List[AgentMessage]] = {}
        self._dead_letter_queue: List[AgentMessage] = []

    def subscribe(self, agent_id: str, handler: Callable[[AgentMessage], None]) -> None:
        if agent_id not in self._subscribers:
            self._subscribers[agent_id] = set()
        self._subscribers[agent_id].add(handler)

    def unsubscribe(self, agent_id: str, handler: Callable[[AgentMessage], None]) -> bool:
        if agent_id in self._subscribers and handler in self._subscribers[agent_id]:
            self._subscribers[agent_id].remove(handler)
            return True
        return False

    def send(self, message: AgentMessage) -> bool:
        self._message_history.append(message)
        handlers = self._subscribers.get(message.receiver, set())

        if not handlers:
            # Enqueue if receiver registered queue
            if message.receiver not in self._pending_queues:
                self._pending_queues[message.receiver] = []
            self._pending_queues[message.receiver].append(message)
            return False

        delivered = False
        for handler in handlers:
            try:
                handler(message)
                delivered = True
            except Exception:
                self._dead_letter_queue.append(message)

        return delivered

    def broadcast(self, message: AgentMessage) -> int:
        message.receiver = "*"
        self._message_history.append(message)

        count = 0
        for agent_id, handlers in self._subscribers.items():
            if agent_id == message.sender:
                continue
            for h in handlers:
                try:
                    h(message)
                    count += 1
                except Exception:
                    self._dead_letter_queue.append(message)
        return count

    def queue(self, agent_id: str) -> List[AgentMessage]:
        return self._pending_queues.get(agent_id, [])

    def pop_queue(self, agent_id: str) -> List[AgentMessage]:
        return self._pending_queues.pop(agent_id, [])

    def history(self, conversation_id: Optional[str] = None) -> List[AgentMessage]:
        if conversation_id:
            return [m for m in self._message_history if m.conversation_id == conversation_id]
        return list(self._message_history)

    def dead_letter(self) -> List[AgentMessage]:
        return list(self._dead_letter_queue)

    def retry(self, message_id: str) -> bool:
        for idx, msg in enumerate(self._dead_letter_queue):
            if msg.id == message_id:
                msg_to_retry = self._dead_letter_queue.pop(idx)
                return self.send(msg_to_retry)
        return False
