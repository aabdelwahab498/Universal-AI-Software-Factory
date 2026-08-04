# Technology Decision Matrix

This matrix provides operational guidance for technology selection, usage scenarios, anti-patterns, and legacy migration rules within the Universal AI Software Factory.

---

## 1. Core Technology Selection Matrix

| Technology | Preferred Category | When to Use | When NOT to Use | Migration / Adaptation Rule |
|---|---|---|---|---|
| **React + TypeScript** | Frontend Factory | Web applications, SaaS dashboards, complex client state. | Simple static documentation, mobile-native builds. | Preserve existing React code; wrap API calls in contract hooks. |
| **Lovable UI** | Frontend Factory | Rapid UI component generation, modern design mockups. | Custom low-level web canvas graphics. | Import components into `frontend/src/components/` and bind to TS DTOs. |
| **ASP.NET Core (C#)** | Backend Factory | Core enterprise APIs, business domain rules, high-throughput microservices. | Simple single-file Python AI scripts. | Primary target for backend refactoring or rewrites. |
| **Entity Framework Core** | Backend ORM | Relational data access, SQL Server & Postgres schema migrations. | NoSQL document-only data models. | Generate EF Core migrations via `database-agent`. |
| **Python + FastAPI** | AI Factory | AI Agents, LLM RAG pipelines, Vector search, Vision, OCR. | Main CRUD business admin backend. | Package as standalone microservice under `ai/`. |
| **LangChain / LlamaIndex** | AI Frameworks | Vector indexing, RAG retrieval chains, agent memory. | Simple non-AI HTTP request handling. | Encapsulate inside Python service modules. |
| **Flutter + Dart** | Mobile Factory | Cross-platform mobile (Android/iOS), tablet, fast web preview. | Web-only SaaS apps with complex browser extensions. | Target platform for mobile development (`flutter run -d chrome`). |
| **PostgreSQL** | Database | Relational data, open-source deployments, PgVector search. | In-memory transient caching. | Default relational database for multi-cloud deployments. |
| **SQL Server** | Database | Enterprise Microsoft ecosystem deployments. | Lightweight edge computing. | Enterprise relational database choice. |
| **Redis** | In-Memory Cache | Distributed session management, API response caching, pub/sub. | Primary persistent relational data storage. | Use alongside Postgres / SQL Server for performance caching. |
| **Nginx** | Infrastructure Gateway | API Gateway routing, SSL termination, reverse proxying. | In-process application logic. | Configured as primary gateway container in `infrastructure/nginx/`. |

---

## 2. Legacy Adaptation & Migration Rules

1. **Legacy Backend Migration**:
   - If an imported project uses legacy PHP or Ruby backend logic, extract business domain rules into `PROJECT_ANALYSIS.md` and rebuild using ASP.NET Core.

2. **Legacy Monolith Decoupling**:
   - If frontend code is tightly coupled inside backend templates (e.g., razor pages or server rendered templates), decouple UI into React/TypeScript components and expose backend methods via REST APIs matching OpenAPI contracts.

3. **AI Capabilities Isolation**:
   - If AI code is embedded directly in backend C# or Node code, extract model orchestration into a dedicated Python FastAPI service in `ai/`.
