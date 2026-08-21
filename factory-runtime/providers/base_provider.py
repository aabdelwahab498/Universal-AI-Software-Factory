import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, AsyncGenerator, Union

class BaseProvider(ABC):
    """
    Abstract Base Class for Enterprise AI Provider Drivers (Runtime v0.6.0).
    Every AI Provider implements this unified driver contract.
    Infrastructure Adapter only — contains zero agent or workflow logic.
    """
    def __init__(self, provider_id: str, config: Optional[Dict[str, Any]] = None):
        self.provider_id = provider_id
        self.config = config or {}
        self.is_connected = False

    async def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize provider driver with configuration parameters."""
        if config:
            self.config.update(config)
        return True

    async def connect(self) -> bool:
        """Establish connection or verify API availability."""
        self.is_connected = True
        return True

    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """Send chat messages and return standard response payload."""
        pass

    @abstractmethod
    async def completion(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Send text prompt and return completion response payload."""
        pass

    @abstractmethod
    async def embeddings(self, text: Union[str, List[str]], **kwargs) -> Dict[str, Any]:
        """Generate vector embeddings for input text."""
        pass

    @abstractmethod
    async def vision(self, image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]:
        """Analyze image with multimodal prompt."""
        pass

    @abstractmethod
    async def tool_call(self, tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """Execute structured tool / function calling request."""
        pass

    @abstractmethod
    async def stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        """Stream token responses asynchronously."""
        yield ""

    @abstractmethod
    async def health(self) -> Dict[str, Any]:
        """Return provider health status and availability metrics."""
        return {"status": "ALIVE", "provider_id": self.provider_id}

    async def shutdown(self) -> None:
        """Gracefully disconnect and cleanup provider resources."""
        self.is_connected = False

    async def invoke(self, prompt: str, system_message: Optional[str] = None, **kwargs) -> str:
        """Legacy invocation bridge for backward compatibility."""
        if system_message:
            messages = [{"role": "system", "content": system_message}, {"role": "user", "content": prompt}]
            res = await self.chat(messages, **kwargs)
        else:
            res = await self.completion(prompt, **kwargs)
        return res.get("content", "")

    def supports_model(self, model_name: str) -> bool:
        """Check if model is supported by provider configuration."""
        supported = self.config.get("models", [])
        if "*" in supported or not supported:
            return True
        return model_name in supported
