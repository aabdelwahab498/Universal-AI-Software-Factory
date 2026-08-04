# Command: Deploy Project

## Purpose
Containerize, validate, and execute zero-downtime production deployment of microservices through the Nginx API gateway.

## Required Agents
- `factory-orchestrator-agent` (Deployment Orchestration)
- `database-agent` (Database Migrations)
- `security-agent` (Environment Verification)

## Input
- Tagged release version (`vX.Y.Z`) and environment target (`staging` or `production`).

## Workflow Steps
1. Execute database migrations (`dotnet ef database update`).
2. Build multi-stage Docker images (`docker compose build`).
3. Deploy containers to staging environment and verify `/healthz` endpoints return HTTP 200 OK.
4. Execute blue-green or rolling container update for production.
5. Re-route Nginx reverse proxy gateway traffic.
6. Run post-deployment smoke tests.

## Output
- Deployed production environment.
- Deployment verification logs.

## Quality Checks
- Zero downtime during container deployment.
- Health check `/healthz` returns HTTP 200 OK.
