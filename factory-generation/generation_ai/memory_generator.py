"""
Memory Generator (v0.19.0)
Generates AI agent conversation memory stores.
"""

from typing import Dict, Any, List, Optional


class MemoryGenerator:
    """
    Generates Agent memory classes.
    """

    def generate_memory_store(self) -> str:
        """Generates conversational memory store code string."""
        return """class ConversationMemory:
    def __init__(self):
        self.history: list[dict] = []

    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
"""
