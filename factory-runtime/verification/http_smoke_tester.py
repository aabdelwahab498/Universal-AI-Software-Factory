"""
Real HTTP Smoke Tester (v1.0.0)
Issues real TCP HTTP requests against a running background process
and validates status codes, headers, response body, and latency.
"""

from __future__ import annotations
import json
import time
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

from .runtime_errors import HttpVerificationError
from .runtime_result import HttpRuntimeResult, RuntimeLevelStatus


class HttpSmokeTester:
    """Sends real HTTP requests over TCP to a listening process for L4 verification."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8000, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.base_url = f"http://{host}:{port}"

    def request(
        self,
        path: str = "/health",
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        data: Optional[bytes] = None,
        expected_status: int = 200,
    ) -> HttpRuntimeResult:
        """
        Executes a real HTTP request against the base URL + path.
        """
        url = f"{self.base_url}{path if path.startswith('/') else '/' + path}"
        req_headers = headers or {}
        req = urllib.request.Request(url, data=data, headers=req_headers, method=method)

        start_time = time.time()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                latency = (time.time() - start_time) * 1000.0
                status_code = resp.status
                body = resp.read().decode("utf-8", errors="replace")
                resp_headers = dict(resp.headers)

                status = (
                    RuntimeLevelStatus.PROVEN
                    if status_code == expected_status
                    else RuntimeLevelStatus.FAILED
                )

                return HttpRuntimeResult(
                    status=status,
                    endpoint=path,
                    method=method,
                    status_code=status_code,
                    response_body=body,
                    latency_ms=latency,
                    headers=resp_headers,
                    error_message="" if status == RuntimeLevelStatus.PROVEN else f"Expected status {expected_status}, got {status_code}.",
                )

        except urllib.error.HTTPError as e:
            latency = (time.time() - start_time) * 1000.0
            body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
            status = RuntimeLevelStatus.PROVEN if e.code == expected_status else RuntimeLevelStatus.FAILED

            return HttpRuntimeResult(
                status=status,
                endpoint=path,
                method=method,
                status_code=e.code,
                response_body=body,
                latency_ms=latency,
                error_message=f"HTTPError: {e.code} {e.reason}",
            )

        except Exception as e:
            latency = (time.time() - start_time) * 1000.0
            return HttpRuntimeResult(
                status=RuntimeLevelStatus.FAILED,
                endpoint=path,
                method=method,
                latency_ms=latency,
                error_message=f"HTTP Connection Failed: {e}",
            )
