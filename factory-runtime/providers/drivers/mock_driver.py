import asyncio
import datetime
from typing import Dict, Any, List, Optional, AsyncGenerator, Union
from ..base_provider import BaseProvider

class MockDriver(BaseProvider):
    def __init__(self, provider_id: str = "mock", config: Optional[Dict[str, Any]] = None):
        super().__init__(provider_id, config or {"models": ["*"]})

    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        last_msg = messages[-1]["content"] if messages else "hello"
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "mock-model"),
            "content": f"Mock chat response to: '{last_msg}'",
            "usage": {"input_tokens": 15, "output_tokens": 20, "total_tokens": 35}
        }

    async def completion(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "mock-model"),
            "content": f"Mock completion response to: '{prompt}'",
            "usage": {"input_tokens": 10, "output_tokens": 15, "total_tokens": 25}
        }

    async def embeddings(self, text: Union[str, List[str]], **kwargs) -> Dict[str, Any]:
        count = len(text) if isinstance(text, list) else 1
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "text-embedding-mock"),
            "embeddings": [[0.1, 0.2, 0.3, 0.4, 0.5] for _ in range(count)],
            "usage": {"total_tokens": count * 5}
        }

    async def vision(self, image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "mock-vision-model"),
            "content": f"Mock vision analysis of image for prompt: '{prompt}'",
            "detected_objects": ["button", "header", "input_box"]
        }

    async def tool_call(self, tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        first_tool = tools[0]["name"] if tools else "default_tool"
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "tool_calls": [
                {
                    "id": "call_mock_123",
                    "type": "function",
                    "function": {
                        "name": first_tool,
                        "arguments": "{\"query\": \"mock_arg\"}"
                    }
                }
            ]
        }

    async def stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        tokens = [f"Mock ", "stream ", "response ", "for: ", f"'{prompt}'"]
        for t in tokens:
            await asyncio.sleep(0.01)
            yield t

    async def health(self) -> Dict[str, Any]:
        return {
            "status": "ALIVE",
            "provider_id": self.provider_id,
            "latency_ms": 1.5,
            "availability": 100.0
        }
