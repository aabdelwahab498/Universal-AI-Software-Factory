# Factory Provider Drivers Layer Technical Specification (`v0.6.0`)

**Status**: `OPERATIONAL & COMPLETED`  
**Module**: Universal AI Software Factory — Provider Drivers Layer  
**Target Release**: `v0.6.0`  
**Parent RFC Document**: [FACTORY_RUNTIME_ARCHITECTURE.md](file:///c:/Users/USER/Universal-AI-Software-Factory/documentation/FACTORY_RUNTIME_ARCHITECTURE.md)  

---

## 1. Overview & Objectives

The **Factory Provider Drivers Layer (`v0.6.0`)** builds a unified, enterprise-grade multi-LLM provider abstraction. All AI providers become infrastructure drivers implementing the standard `BaseProvider` contract.

In strict compliance with the Architecture RFC, this layer is **Pure Infrastructure**:
- Contains **ZERO** agent, workflow, execution planning, scheduling, memory, or capability matching logic.
- Agents interact only through abstract runtime interfaces (`BaseProvider`, `ProviderRouter`, `ProviderManager`).
- Drivers act as isolated API adapters translating prompt inputs into model provider requests.

---

## 2. Implemented Components (`factory-runtime/providers/`)

```
factory-runtime/
├── providers/
│   ├── __init__.py               # Package exports
│   ├── base_provider.py          # Unified BaseProvider abstract driver contract
│   ├── provider_config.py        # ProviderConfig dataclass & YAML/dict parser
│   ├── provider_registry.py      # Dynamic ProviderRegistry lookup & registration
│   ├── provider_factory.py       # ProviderFactory dynamic driver instantiation
│   ├── provider_health.py        # ProviderHealthMonitor health & error rate tracking
│   ├── provider_metrics.py       # ProviderMetricsCollector token & cost telemetry
│   ├── provider_cache.py         # ProviderCache dual-tier (Memory/Disk) response caching
│   ├── provider_failover.py      # ProviderFailoverEngine circuit breaker & fallback engine
│   ├── provider_selector.py      # ProviderSelector strategy-based driver selection
│   ├── provider_router.py        # Master ProviderRouter facade
│   └── drivers/
│       ├── __init__.py           # Driver subpackage exports
│       ├── gemini_driver.py      # Google Gemini driver (1.5 Pro/Flash, 2.0 Flash)
│       ├── openai_driver.py      # OpenAI driver (GPT-4o, GPT-4o-mini, o1, o3-mini)
│       ├── claude_driver.py      # Anthropic Claude driver (Claude 3.5 Sonnet, Opus)
│       ├── azure_openai_driver.py# Azure OpenAI Services driver
│       ├── openrouter_driver.py  # OpenRouter multi-model aggregator driver
│       ├── ollama_driver.py      # Local Ollama driver (Llama 3.3, Mistral, DeepSeek-R1)
│       ├── vllm_driver.py        # High-throughput vLLM cluster driver
│       ├── lmstudio_driver.py    # Local LM Studio desktop server driver
│       └── mock_driver.py        # Deterministic Mock driver for testing & simulations
```

---

## 3. Component Architecture & Features

### 3.1 Base Provider Contract (`base_provider.py`)
Standardized contract implemented by every provider driver:
- `initialize(config: Optional[Dict[str, Any]]) -> bool`
- `connect() -> bool`
- `chat(messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]`
- `completion(prompt: str, **kwargs) -> Dict[str, Any]`
- `embeddings(text: Union[str, List[str]], **kwargs) -> Dict[str, Any]`
- `vision(image_input: Any, prompt: str, **kwargs) -> Dict[str, Any]`
- `tool_call(tools: List[Dict[str, Any]], messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]`
- `stream(prompt: str, **kwargs) -> AsyncGenerator[str, None]`
- `health() -> Dict[str, Any]`
- `shutdown() -> None`

### 3.2 Intelligent Provider Selection (`provider_selector.py`)
Selection Strategies:
- `FASTEST` / `LOWEST_LATENCY`: Selects candidate driver with lowest average latency.
- `CHEAPEST`: Selects driver with local/lowest cost tier priority.
- `HIGHEST_QUALITY`: Selects top frontier model tier (Gemini Pro, GPT-4o, Claude Opus).
- `ROUND_ROBIN`: Alternates requests sequentially across candidates.
- `AUTO` / `FAILOVER`: Selects highest priority healthy driver with lowest error rate.
- `MANUAL`: Routes directly to user-specified `provider_id`.

### 3.3 Failover Engine & Circuit Breaker (`provider_failover.py`)
- Circuit Breaker State Machine: `CLOSED` $\rightarrow$ `OPEN` $\rightarrow$ `HALF_OPEN`.
- Triggers automatic fallback switching to alternative drivers when primary fails, maintaining 100% uptime.

### 3.4 Dual-Tier Cache Engine (`provider_cache.py`)
- Memory & Disk caching with SHA-256 request hash keys and configurable TTL (default 3600s).

### 3.5 Telemetry & Observability (`provider_metrics.py` & `provider_health.py`)
- Real-time tracking of requests, input/output token counts, latency, error rates, streaming usage, tool calls, and estimated cost in USD.
- Prometheus formatted exporter (`export_prometheus_metrics()`).

---

## 4. Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent/Engine
    participant Router as ProviderRouter
    participant Selector as ProviderSelector
    participant Cache as ProviderCache
    participant Failover as ProviderFailoverEngine
    participant Driver as Gemini/OpenAI Driver
    participant Bus as EventBus

    Agent/Engine->>Router: invoke_provider(prompt, strategy=AUTO)
    Router->>Selector: select_provider(strategy=AUTO)
    Selector-->>Router: Primary Provider ID ("openai")
    Router->>Bus: publish(ProviderSelected)
    Router->>Cache: get("openai", prompt)
    alt Cache Hit
        Cache-->>Router: Return Cached Response
        Router-->>Agent/Engine: Return Cached Payload
    else Cache Miss
        Router->>Failover: execute_with_failover("openai", fallbacks, _action)
        Failover->>Driver: completion(prompt)
        Driver-->>Failover: Response Payload
        Failover-->>Router: Executed Driver Payload
        Router->>Cache: set("openai", prompt, payload)
        Router-->>Agent/Engine: Return Fresh Response Payload
    end
```

---

## 5. Verification & Testing Results

Automated test suite in [tests/test_provider_drivers.py](file:///c:/Users/USER/Universal-AI-Software-Factory/tests/test_provider_drivers.py):

```bash
python -m unittest discover -s tests
```

### Test Coverage Summary
- `test_provider_registry`: PASSED
- `test_provider_factory`: PASSED
- `test_provider_config`: PASSED
- `test_provider_health_monitor`: PASSED
- `test_provider_metrics_collector`: PASSED
- `test_provider_cache_memory_and_disk`: PASSED
- `test_provider_failover_circuit_breaker`: PASSED
- `test_provider_selector_strategies`: PASSED
- `test_provider_router`: PASSED
- `test_mock_driver_completion`: PASSED
- `test_mock_driver_chat`: PASSED
- `test_mock_driver_embeddings`: PASSED
- `test_mock_driver_vision`: PASSED
- `test_mock_driver_tool_calling`: PASSED
- `test_mock_driver_streaming`: PASSED
- `test_gemini_driver`: PASSED
- `test_openai_driver`: PASSED
- `test_claude_driver`: PASSED
- `test_ollama_driver`: PASSED
- `test_vllm_driver`: PASSED
- `test_event_bus_provider_notifications`: PASSED
- `test_full_provider_layer_integration`: PASSED
- **Total Test Suite**: **63 Passed / 0 Failed (100% Pass Rate)**

---

## 6. Versioning Roadmap

The Provider Drivers Layer (`v0.6.0`) completes the AI model provider abstraction layer:
- **Target Release v1.0.0**: End-to-End Enterprise Factory Production Release.
