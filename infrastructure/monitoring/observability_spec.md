# Factory Observability & Monitoring Specification

## Logging Standards
- **Structured JSON Format**: All services (ASP.NET Core, FastAPI, Node) MUST log in JSON format with standard field schemas:
  - `timestamp` (ISO 8601 UTC)
  - `level` (INFO, WARN, ERROR, FATAL)
  - `service_name`
  - `correlation_id` (propagated across HTTP request headers)
  - `message`

## Metrics & Observability
- All microservices MUST expose a `/metrics` or `/healthz` endpoint for Prometheus scraping.
- Critical Metrics Tracked:
  - Request throughput (RPS).
  - Error rates (HTTP 5xx percentage).
  - P95 / P99 latency.
  - Database connection pool usage.
