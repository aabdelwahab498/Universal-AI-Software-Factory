# LLM Provider Guide (v0.20.4 Multi-Provider Layer)

## Overview

The `LLMRouter` manages multi-provider fallback chains across **OpenAI**, **Google Gemini**, and **vLLM Local** models with token counting and cost tracking.

## Configuration

Set environment variables:

```bash
export OPENAI_API_KEY="sk-..."
export GEMINI_API_KEY="AIzaSy..."
export VLLM_ENDPOINT_URL="http://localhost:8000/v1"
```

## Python Usage Example

```python
from llm import LLMRouter, OpenAIProvider, GeminiProvider, VLLMProvider

# Initialize multi-provider router
router = LLMRouter(providers=[
    OpenAIProvider(model_name="gpt-4o-mini"),
    GeminiProvider(model_name="gemini-1.5-flash"),
    VLLMProvider(endpoint_url="http://localhost:8000/v1")
])

# Generate response with automatic failover
response = router.generate(
    prompt="Design a clean microservices architecture for an EdTech SaaS.",
    system_prompt="You are Chief Software Architect."
)

print("Provider Used:", response.provider_name)
print("Model Used:", response.model_name)
print("Content:", response.content)
print("Prompt Tokens:", response.metrics.prompt_tokens)
print("Completion Tokens:", response.metrics.completion_tokens)
print("Estimated Cost USD: $", response.metrics.estimated_cost_usd)
```
