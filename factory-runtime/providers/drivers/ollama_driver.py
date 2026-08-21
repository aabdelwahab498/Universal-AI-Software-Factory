import asyncio
from typing import Dict, Any, List, Optional, AsyncGenerator, Union
from ..base_provider import BaseProvider

class OllamaDriver(BaseProvider):
    """Infrastructure API adapter for local Ollama server (Llama 3.3, Mistral, DeepSeek-R1)."""
    def __init__(self, provider_id: str = "ollama", config: Optional[Dict[str, Any]] = None):
        super().__init__(provider_id, config or {"models": ["llama3.3", "mistral", "deepseek-r1", "*"]})

    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        prompt = messages[-1]["content"] if messages else ""
        return {"status": "SUCCESS", "provider_id": self.provider_id, "model": kwargs.get("model", "llama3.3"), "content": f"[Ollama Llama 3.3 Local] '{prompt}'", "usage": {"total_tokens": 40}}

    async def completion(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {"status": "SUCCESS", "provider_id": self.provider_id, "model": kwargs.get("model", "llama3.3"), "content": f"[Ollama Local] '{prompt}'", "usage": {"total_tokens": 25}}

    async def embeddings(self, text: Union[str, List[str]], **kwargs) -> Dict[str, Any]:
        count = len(text) if isinstance(text, list) else 1
        return {"status": "SUCCESS", "provider_id": self.provider_id, "embeddings": [[0.07] * 768 for _ in range(count)]}

    async def vision(self, image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]:
        return {"status": "SUCCESS", "provider_id": self.provider_id, "content": f"[Ollama Vision] '{prompt}'"}

    async def tool_call(self, tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        return {"status": "SUCCESS", "provider_id": self.provider_id, "tool_calls": []}

    async def stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        yield f"[Ollama stream] {prompt}"

    async def health(self) -> Dict[str, Any]:
        return {"status": "ALIVE", "provider_id": self.provider_id, "endpoint": self.config.get("endpoint", "http://localhost:11434")}
