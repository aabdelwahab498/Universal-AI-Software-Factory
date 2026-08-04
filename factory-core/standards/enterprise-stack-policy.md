# Enterprise Stack Policy

This document defines the non-negotiable default technology decisions, architectural responsibilities, factory boundaries, and infrastructure standards for all software projects developed, maintained, or imported into the Universal AI Software Factory.

---

## 1. Default Enterprise Architecture

### 1.1 Frontend Factory
- **Primary Technology Stack**: React, TypeScript, Lovable-generated interfaces.
- **Responsibilities**: User Interface rendering, client-side routing, presentation state management.
- **Non-Negotiable Rules**:
  1. Frontend is responsible **only** for presentation.
  2. **No Direct Database Access**: Frontend must never contain database drivers or connection strings.
  3. **No Direct AI Provider Access**: Frontend must never hold LLM API keys or invoke OpenAI/Gemini APIs directly.
  4. **No Business Logic Ownership**: Business validation and domain rules belong exclusively to the Backend.
  5. **API Communication Only**: Frontend communicates with external services exclusively through REST/GraphQL APIs matching contracts in `contracts/api-contracts/`.

---

### 1.2 Backend Factory
- **Primary Technology Stack**: ASP.NET Core, C#, .NET 8+.
- **Preferred Technologies**: Entity Framework Core, SQL Server, PostgreSQL, Redis, SignalR.
- **Responsibilities**:
  - Core Business Logic & Domain Validation.
  - Authentication (JWT / OAuth2 / Identity) & Authorization (RBAC).
  - RESTful / GraphQL API endpoints.
  - Enterprise workflows & third-party system integrations.
  - Real-time communications (SignalR websockets).

---

### 1.3 AI Factory
- **Primary Technology Stack**: Python 3.11+.
- **Core Frameworks**: FastAPI, LangChain, LlamaIndex, Pydantic.
- **Responsibilities**:
  - AI Agents & Multi-Agent Systems.
  - Retrieval-Augmented Generation (RAG) pipelines.
  - LLM Orchestration & prompt management.
  - Knowledge systems & vector database indexing.
  - Multimodal capabilities: Speech, Vision, Document OCR.
- **Non-Negotiable Rules**:
  1. **No Direct Frontend Communication**: AI microservices do NOT expose public endpoints directly to web/mobile clients.
  2. **Backend Contract Integration**: All AI capabilities are exposed through backend contract DTOs matching OpenAPI specifications.

---

### 1.4 Mobile Factory
- **Primary Technology Stack**: Flutter, Dart.
- **Target Viewports**: Android, iOS, Tablet, Flutter Web Preview.
- **Rapid Preview Command**:
  ```bash
  flutter run -d chrome
  ```
- **Non-Negotiable Rules**:
  1. **API Consumption Only**: Mobile apps consume backend API contracts exclusively.
  2. **No Direct Database Access**: Mobile applications must never connect directly to relational or vector databases.

---

## 2. API Communication Standard

- **Protocol Standards**: REST APIs (primary), GraphQL (when requested for complex nested client queries), OpenAPI 3.0+ contract specs.
- **Non-Negotiable Rules**:
  1. **Strict Versioning**: APIs MUST be versioned explicitly in URI paths (`/api/v1/`, `/api/v2/`).
  2. **Backward Compatibility**: Schema additions must be optional; breaking payload changes require a major version bump and a 6-month deprecation period.
  3. **Complete OpenAPI Documentation**: Every exposed endpoint must have a matching OpenAPI schema spec in `contracts/api-contracts/`.

---

## 3. Database Standard

- **Supported Databases**: SQL Server (Enterprise relational), PostgreSQL (Open-source relational & PgVector).
- **Caching & In-Memory Storage**: Redis (Session storage, API caching, pub/sub messaging).
- **Non-Negotiable Rules**:
  1. **Backend Database Access Ownership**: Direct database connections and migrations belong strictly to the Backend and Database Agents.

---

## 4. Infrastructure Standard

- **Deployment Technologies**: Docker, Docker Compose, Nginx (Reverse Proxy Gateway), Linux VPS / Cloud Hosting.
- **Mandatory Production Requirements**:
  1. **SSL / TLS**: HTTPS enforced across all external client communication.
  2. **Environment Variable Injection**: Zero hardcoded secrets; configuration loaded strictly via environment variables.
  3. **Structured Observability**: Structured JSON logging and Prometheus/Health metrics (`/healthz`).
  4. **Backup Strategy**: Automated daily database backups with point-in-time recovery (PITR) capability.

---

## 5. Technology Decision Rules (Onboarding & Migration)

When analyzing and processing newly imported software projects:

1. **Frontend Rule**:
   If an existing frontend exists (React, Angular, Vue), preserve the UI layer unless a full migration is explicitly approved by the Lead Architect.

2. **Backend Replacement Rule**:
   If a backend replacement or rewrite is required, prefer **ASP.NET Core (C#)** as the primary enterprise backend.

3. **AI Integration Rule**:
   If AI capabilities (RAG, LLMs, Vision, OCR) are required, create a dedicated **Python / FastAPI** AI service.

4. **Mobile Integration Rule**:
   If a mobile application is required, build or migrate to a **Flutter / Dart** application supporting `flutter run -d chrome`.
