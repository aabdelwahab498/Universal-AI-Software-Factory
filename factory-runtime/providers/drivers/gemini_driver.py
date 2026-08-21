import os
import json
import socket
import asyncio
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional, AsyncGenerator, Union, Tuple
from ..base_provider import BaseProvider

class GeminiDriver(BaseProvider):
    """Infrastructure API adapter for Google Gemini (Gemini 1.5 Pro/Flash, 2.0 Flash)."""
    def __init__(self, provider_id: str = "gemini", config: Optional[Dict[str, Any]] = None):
        super().__init__(provider_id, config or {"models": ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0-flash", "*"]})

    def _resolve_api_key(self, kwargs: Dict[str, Any]) -> Tuple[Optional[str], bool]:
        tenant_id = kwargs.get("tenant_id") or kwargs.get("tenant_context")
        if isinstance(tenant_id, dict):
            tenant_id = tenant_id.get("tenant_id")

        explicit_key = kwargs.get("api_key")
        if explicit_key:
            return explicit_key, True

        from ..tenant_credential_resolver import TenantCredentialResolver
        resolver = TenantCredentialResolver.get_instance()
        res_key, present = resolver.resolve(tenant_id, self.provider_id)
        if present and res_key:
            return res_key, True

        cfg_key = self.config.get("api_key")
        if cfg_key:
            if cfg_key.startswith("${") and cfg_key.endswith("}"):
                cfg_key = os.environ.get(cfg_key[2:-1])
            if cfg_key:
                return cfg_key, True

        return None, False

    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        mode = kwargs.get("mode") or self.config.get("mode", "mock")
        if mode == "live":
            return await self._live_chat(messages, **kwargs)

        prompt = messages[-1]["content"] if messages else ""
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "gemini-1.5-pro"),
            "content": f"[Gemini 1.5 Pro] Response: '{prompt}'",
            "usage": {"input_tokens": 20, "output_tokens": 30, "total_tokens": 50},
            "metadata": {"mode": "mock", "credential_present": self._resolve_api_key(kwargs)[1]}
        }

    async def completion(self, prompt: str, **kwargs) -> Dict[str, Any]:
        mode = kwargs.get("mode") or self.config.get("mode", "mock")
        if mode == "live":
            return await self.chat([{"role": "user", "content": prompt}], **kwargs)

        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": kwargs.get("model", "gemini-1.5-pro"),
            "content": f"[Gemini 1.5 Pro] Completion: '{prompt}'",
            "usage": {"input_tokens": 15, "output_tokens": 25, "total_tokens": 40},
            "metadata": {"mode": "mock", "credential_present": self._resolve_api_key(kwargs)[1]}
        }

    async def _live_chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        api_key, cred_present = self._resolve_api_key(kwargs)
        if not cred_present or not api_key:
            return {
                "status": "PROVIDER_UNAVAILABLE",
                "provider_id": self.provider_id,
                "model": kwargs.get("model", "gemini-1.5-pro"),
                "content": "",
                "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
                "error": "Gemini API key unavailable in environment or config.",
                "metadata": {"mode": "live", "credential_present": False, "error_type": "PROVIDER_UNAVAILABLE"}
            }

        model = kwargs.get("model", "gemini-1.5-pro")
        endpoint = kwargs.get("endpoint") or self.config.get("endpoint") or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        if "key=" not in endpoint:
            endpoint = f"{endpoint}?key={api_key}"
        timeout = float(kwargs.get("timeout") or self.config.get("timeout", 30.0))

        contents = []
        for m in messages:
            role = "user" if m.get("role") in ("user", "system") else "model"
            contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})

        payload = json.dumps({"contents": contents}).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        try:
            res_data, status_code = self._execute_http_request(endpoint, payload, headers, timeout)
            data = json.loads(res_data)
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            content = parts[0].get("text", "") if parts else ""
            usage_meta = data.get("usageMetadata", {})
            usage = {
                "input_tokens": usage_meta.get("promptTokenCount", 0),
                "output_tokens": usage_meta.get("candidatesTokenCount", 0),
                "total_tokens": usage_meta.get("totalTokenCount", 0)
            }

            return {
                "status": "SUCCESS",
                "provider_id": self.provider_id,
                "model": model,
                "content": content,
                "usage": usage,
                "metadata": {"mode": "live", "credential_present": True, "status_code": status_code}
            }
        except urllib.error.HTTPError as http_err:
            code = http_err.code
            err_body = (http_err.read() or b"").decode("utf-8", errors="ignore")[:500]
            if code in (401, 403):
                err_status = "AUTHENTICATION_ERROR"
            elif code == 429:
                err_status = "RATE_LIMITED"
            elif code == 400:
                err_status = "INVALID_REQUEST"
            else:
                err_status = "PROVIDER_ERROR"

            return {
                "status": err_status,
                "provider_id": self.provider_id,
                "model": model,
                "content": "",
                "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
                "error": f"HTTP {code}: {err_body}",
                "metadata": {"mode": "live", "credential_present": True, "status_code": code, "error_type": err_status}
            }
        except (urllib.error.URLError, TimeoutError, socket.timeout) as net_err:
            is_timeout = "timeout" in str(net_err).lower() or isinstance(net_err, (TimeoutError, socket.timeout))
            err_status = "TIMEOUT" if is_timeout else "NETWORK_ERROR"
            return {
                "status": err_status,
                "provider_id": self.provider_id,
                "model": model,
                "content": "",
                "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
                "error": str(net_err),
                "metadata": {"mode": "live", "credential_present": True, "error_type": err_status}
            }
        except Exception as ex:
            return {
                "status": "PROVIDER_ERROR",
                "provider_id": self.provider_id,
                "model": model,
                "content": "",
                "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
                "error": str(ex),
                "metadata": {"mode": "live", "credential_present": True, "error_type": "PROVIDER_ERROR"}
            }

    def _execute_http_request(self, endpoint: str, payload: bytes, headers: Dict[str, str], timeout: float) -> Tuple[str, int]:
        req = urllib.request.Request(endpoint, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return body, resp.status

    async def embeddings(self, text: Union[str, List[str]], **kwargs) -> Dict[str, Any]:
        count = len(text) if isinstance(text, list) else 1
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": "text-embedding-004",
            "embeddings": [[0.01 * (i+1) for i in range(768)] for _ in range(count)],
            "usage": {"total_tokens": count * 10}
        }

    async def vision(self, image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "model": "gemini-1.5-pro-vision",
            "content": f"[Gemini Multimodal] Analyzed image with prompt: '{prompt}'"
        }

    async def tool_call(self, tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        tool_name = tools[0]["name"] if tools else "gemini_function"
        return {
            "status": "SUCCESS",
            "provider_id": self.provider_id,
            "tool_calls": [{"id": "call_gemini_01", "type": "function", "function": {"name": tool_name, "arguments": "{}"}}]
        }

    async def stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        tokens = ["[Gemini ", "stream] ", f"Response for: '{prompt}'"]
        for t in tokens:
            await asyncio.sleep(0.01)
            yield t

    async def health(self) -> Dict[str, Any]:
        return {"status": "ALIVE", "provider_id": self.provider_id, "api_endpoint": self.config.get("endpoint", "https://generativelanguage.googleapis.com")}
