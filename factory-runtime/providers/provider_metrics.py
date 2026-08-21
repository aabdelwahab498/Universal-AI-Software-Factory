import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

@dataclass
class TelemetryCounter:
    requests: int = 0
    errors: int = 0
    retries: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    streaming_requests: int = 0
    tool_calls: int = 0
    estimated_cost_usd: float = 0.0
    total_latency: float = 0.0

class ProviderMetricsCollector:
    def __init__(self):
        self._counters: Dict[str, TelemetryCounter] = {}

    def get_counter(self, provider_id: str) -> TelemetryCounter:
        if provider_id not in self._counters:
            self._counters[provider_id] = TelemetryCounter()
        return self._counters[provider_id]

    def record_request(
        self,
        provider_id: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        latency: float = 0.0,
        is_streaming: bool = False,
        is_tool_call: bool = False,
        is_error: bool = False,
        retries: int = 0,
        estimated_cost: float = 0.0
    ) -> None:
        c = self.get_counter(provider_id)
        c.requests += 1
        c.input_tokens += input_tokens
        c.output_tokens += output_tokens
        c.total_latency += latency
        c.retries += retries
        c.estimated_cost_usd += estimated_cost

        if is_streaming:
            c.streaming_requests += 1
        if is_tool_call:
            c.tool_calls += 1
        if is_error:
            c.errors += 1

    def get_summary(self, provider_id: str) -> Dict[str, Any]:
        c = self.get_counter(provider_id)
        success_pct = 100.0 if c.requests == 0 else ((c.requests - c.errors) / c.requests) * 100.0
        avg_latency = 0.0 if c.requests == 0 else c.total_latency / c.requests

        return {
            "provider_id": provider_id,
            "total_requests": c.requests,
            "successful_requests": c.requests - c.errors,
            "failed_requests": c.errors,
            "retries": c.retries,
            "success_rate_percent": round(success_pct, 2),
            "input_tokens": c.input_tokens,
            "output_tokens": c.output_tokens,
            "total_tokens": c.input_tokens + c.output_tokens,
            "streaming_requests": c.streaming_requests,
            "tool_calls": c.tool_calls,
            "average_latency_seconds": round(avg_latency, 3),
            "estimated_cost_usd": round(c.estimated_cost_usd, 5)
        }

    def export_prometheus_metrics(self) -> str:
        lines = ["# HELP provider_requests_total Total API requests per provider"]
        for p_id, c in self._counters.items():
            lines.append(f'provider_requests_total{{provider="{p_id}"}} {c.requests}')
            lines.append(f'provider_errors_total{{provider="{p_id}"}} {c.errors}')
            lines.append(f'provider_tokens_input{{provider="{p_id}"}} {c.input_tokens}')
            lines.append(f'provider_tokens_output{{provider="{p_id}"}} {c.output_tokens}')
            lines.append(f'provider_cost_usd_total{{provider="{p_id}"}} {c.estimated_cost_usd}')
        return "\n".join(lines)
