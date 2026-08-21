import asyncio
from typing import Dict, Any, List, Optional, AsyncGenerator, Union
from ..base_provider import BaseProvider

class AzureOpenAIDriver(BaseProvider):
    """Infrastructure API adapter for Azure OpenAI Services."""
    def __init__(self, provider_id: str = "azure_openai", config: Optional[Dict[str, Any]] = None):
        super().__init__(provider_id, config or {"models": ["*"]})

    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        prompt = messages[-1]["content"] if messages else ""
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "azure-gpt-4o"),
            "content": f"[Azure OpenAI] Response: '{prompt}'",
            "usage": {"input_tokens": 10, "output_tokens": 15, "total_tokens": 25}
        }

    async def completion(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "azure-gpt-4o"),
            "content": f"[Azure OpenAI] Completion: '{prompt}'",
            "usage": {"input_tokens": 10, "output_tokens": 15, "total_tokens": 25}
        }

    async def embeddings(self, text: Union[str, List[str]], **kwargs) -> Dict[str, Any]:
        count = len(text) if isinstance(text, list) else 1
        return {"status": "SUCCESS", "provider_id": self.provider_id, "embeddings": [[0.05] * 1536 for _ in range(count)]}

    async def vision(self, image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]:
        return {"status": "SUCCESS", "provider_id": self.provider_id, "content": f"[Azure Vision] '{prompt}'"}

    async def tool_call(self, tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        return {"status": "SUCCESS", "provider_id": self.provider_id, "tool_calls": []}

    async def stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        yield f"[Azure OpenAI stream] {prompt}"

    async def health(self) -> Dict[str, Any]:
        return {"status": "ALIVE", "provider_id": self.provider_id}
