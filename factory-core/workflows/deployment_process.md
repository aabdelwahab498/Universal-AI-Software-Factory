# Workflow: Deployment Process

Procedures for containerization, staging validation, and zero-downtime production deployment:

## 1. Containerization Phase
- Build Docker container images for Frontend, Backend, AI, and Nginx Gateway:
  ```bash
  docker compose -f infrastructure/docker/docker-compose.yml build
  ```

## 2. Staging Deployment & Health Checks
- Deploy containers to Staging environment.
- Verify health check endpoints (`/healthz`) return HTTP 200 OK.
- Run smoke tests against API Gateway routes.

## 3. Production Rollout Strategy
- Execute database migrations (`dotnet ef database update`).
- Trigger rolling or blue-green container deployment.
- Re-route Nginx gateway traffic to updated instances.

## 4. Post-Deployment Observability & Rollback
- Monitor error rates, memory consumption, and latency metrics.
- If error threshold exceeds 1%, immediately trigger rollback script to revert container images and routing.
