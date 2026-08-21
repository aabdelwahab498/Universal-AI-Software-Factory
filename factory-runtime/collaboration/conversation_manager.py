from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .agent_message import AgentMessage

@dataclass
class ConversationThread:
    conversation_id: str
    topic: str
    participants: List[str] = field(default_factory=list)
    messages: List[AgentMessage] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

class ConversationManager:
    """
    Manages active multi-turn agent conversation threads and participant lists.
    """
    def __init__(self):
        self._threads: Dict[str, ConversationThread] = {}

    def start_thread(self, conversation_id: str, topic: str, participants: List[str]) -> ConversationThread:
        thread = ConversationThread(
            conversation_id=conversation_id,
            topic=topic,
            participants=participants
        )
        self._threads[conversation_id] = thread
        return thread

    def add_message(self, message: AgentMessage) -> None:
        if message.conversation_id not in self._threads:
            self._threads[message.conversation_id] = ConversationThread(
                conversation_id=message.conversation_id,
                topic="Dynamic Conversation",
                participants=[message.sender, message.receiver] if message.receiver != "*" else [message.sender]
            )

        thread = self._threads[message.conversation_id]
        thread.messages.append(message)
        if message.sender not in thread.participants:
            thread.participants.append(message.sender)
        if message.receiver != "*" and message.receiver not in thread.participants:
            thread.participants.append(message.receiver)

    def get_thread(self, conversation_id: str) -> Optional[ConversationThread]:
        return self._threads.get(conversation_id)

    def list_threads(self) -> List[ConversationThread]:
        return list(self._threads.values())
