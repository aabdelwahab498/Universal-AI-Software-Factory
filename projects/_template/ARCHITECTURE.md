# Project Architecture

## High-Level System Architecture
[Insert System Topology Diagram or Description]

```
                       +-------------------+
                       |   Client Apps     |
                       |  (React/Flutter)  |
                       +---------+---------+
                                 | HTTP / REST (OpenAPI Contract)
                                 v
                       +-------------------+
                       |    API Gateway    |
                       |      (Nginx)      |
                       +----+---------+----+
                            |         |
             +--------------+         +--------------+
             |                                       |
             v                                       v
+------------------------+              +------------------------+
|    Backend Factory     |              |       AI Factory       |
|    (ASP.NET Core)      |              |   (Python / FastAPI)   |
+-----------+------------+              +-----------+------------+
            |                                       |
            +-------------------+-------------------+
                                |
                                v
               +---------------------------------+
               |        Data Infrastructure      |
               | (Postgres / SQL Server / Redis) |
               +---------------------------------+
```

## Component Breakdown

### 1. Frontend Component (`frontend/`)
- **Technology Stack**: React, TypeScript, Vite/Next.js, Tailwind CSS / Vanilla CSS.
- **Responsibilities**: User Interface, State Management, Client Routing, API Consumption.
- **Forbidden**: Business logic, Direct DB connections, Secret storing.

### 2. Backend Component (`backend/`)
- **Technology Stack**: ASP.NET Core 8+, C#, Entity Framework Core.
- **Responsibilities**: Core Business Logic, Authentication (JWT/OAuth), Authorization, Relational Data Persistence.
- **Data Stores**: SQL Server / PostgreSQL, Redis Cache.

### 3. AI Component (`ai/`)
- **Technology Stack**: Python 3.11+, FastAPI, LangChain / LlamaIndex, Vector Database.
- **Responsibilities**: LLM Orchestration, RAG Pipelines, Vision/Speech processing, OCR.

### 4. Mobile Component (`mobile/`)
- **Technology Stack**: Flutter, Dart.
- **Target Platforms**: Android, iOS, Web Preview (`flutter run -d chrome`).

### 5. Infrastructure Component (`infrastructure/`)
- **Containerization**: Docker Compose / Kubernetes.
- **Reverse Proxy**: Nginx.

## Cross-Cutting Concerns
- **Authentication & Authorization**: Bearer Tokens (JWT) / OAuth2.
- **Observability**: Structured Logging (Serilog/OpenTelemetry), Prometheus metrics, Health Check endpoints (`/healthz`).
