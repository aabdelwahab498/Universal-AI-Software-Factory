# Universal AI Software Factory Handbook

Welcome to the Universal AI Software Factory.

## Operational Philosophy
The factory provides a modular, standardized engineering workspace designed to onboard, build, test, deploy, and maintain diverse software products without coupling to any single domain application.

## Production Factories Overview
1. **Frontend Factory**: React, TypeScript, Lovable UI systems.
2. **Backend Factory**: ASP.NET Core, C#, EF Core, SQL Server, PostgreSQL, Redis.
3. **AI Factory**: Python, FastAPI, LLM Orchestration, RAG, Vector DBs, Vision/OCR.
4. **Mobile Factory**: Flutter, Dart, multi-platform, fast web preview (`flutter run -d chrome`).
5. **Infrastructure Factory**: Docker, Nginx, deployment pipelines, monitoring.

## Getting Started
- To onboard a project, follow `factory-core/workflows/project_onboarding.md`.
- Memory templates reside in `projects/_template/`.
- All inter-service communications MUST adhere to OpenAPI specs in `contracts/api-contracts/`.
