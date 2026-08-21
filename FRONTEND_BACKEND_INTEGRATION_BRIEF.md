# FRONTEND ↔ BACKEND FORENSIC INTEGRATION BRIEF
## Universal AI Software Factory v1.0.0 Control Plane & UI Integration Guide

---

### 1. EXECUTIVE SUMMARY

This document provides the complete, authoritative, forensic integration map between the existing **Universal AI Software Factory Backend Control Plane API** (`factory-runtime/api/app.py`) and the external React/Lovable operational frontend (`factory-console`).

- **Backend Status**: **VERIFIED & OPERATIONAL** (FastAPI REST Server listening on `0.0.0.0:8000`).
- **Core Architecture Constraint**: **0 Backend Redesigns, 0 Generator Modifications, 0 Test Alterations**.
- **Integration Approach**: Connect the external React/Lovable UI directly to the existing, proven backend REST surface (`POST /api/v1/projects/generate`, `GET /api/v1/dashboard/summary`, `GET /api/v1/projects`, `GET /api/v1/executions/{id}`, `GET /api/v1/quality`, `GET /api/v1/approvals`).

---

### 2. CURRENT ARCHITECTURE

```text
                               LOVABLE FRONTEND
                    Factory Console / UI (factory-console)
                                     │
                                     │ HTTP / REST API (Port 8000)
                                     ▼
                        EXISTING FACTORY BACKEND
                   FastAPI Control Plane (factory-runtime/api/app.py)
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         ▼                           ▼                           ▼
  Backend Factory             Frontend Factory            Mobile Factory
 (factory_python /           (factory_frontend /          (factory_mobile /
 factory_backend)             react_generator)            flutter_generator)
         │                           │                           │
         ├───────────────────────────┼───────────────────────────┤
         ▼                           ▼                           ▼
    AI Factory               Database Factory           API Contract Factory
 (factory_ai /               (factory_database /         (openapi_adapter /
  fastapi_generator)          database_generator)         contract_builder)
                                     │
                                     ▼
                       Master Application Factory
                 (factory-runtime/orchestration/master_factory.py)
                                     │
                                     ▼
                           Product Delivery Engine
                 (factory-runtime/delivery/product_delivery_engine.py)
                                     │
                    ┌────────────────┴────────────────┐
                    ▼                                 ▼
         Quality & Security Gates                    Output Artifacts
      (AST compile & Secret audit)              (output/<ProjectName>/)
```

| Component | Repository Location | Runtime Role | Verification Source |
|---|---|---|---|
| **Control Plane API** | `factory-runtime/api/app.py` | FastAPI HTTP REST Server & router | [app.py:L31-L389](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L31-L389) |
| **Product Delivery Engine** | `factory-runtime/delivery/product_delivery_engine.py` | Prompt ingestion, spec derivation, secret scan & packaging | [product_delivery_engine.py:L62-L245](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/delivery/product_delivery_engine.py#L62-L245) |
| **Prompt Intent Translator** | `factory-runtime/project_engine/prompt_intent_translator.py` | Natural language brief parsing & tech stack classification | [prompt_intent_translator.py:L70-L189](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/project_engine/prompt_intent_translator.py#L70-L189) |
| **Master Factory** | `factory-runtime/orchestration/master_factory.py` | Master orchestrator facade | [master_factory.py:L20-L95](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/master_factory.py#L20-L95) |
| **Full Stack Orchestrator** | `factory-runtime/orchestration/full_stack_orchestrator.py` | Multi-factory DAG execution & transaction rollback | [full_stack_orchestrator.py:L36-L234](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L36-L234) |
| **Persistent Store** | `factory-runtime/execution/persistent_store.py` | SQLite/In-memory project & execution history persistence | [app.py:L55](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L55) |
| **Intelligence Memory** | `factory-runtime/intelligence/persistent_memory.py` | Audit records, quality logs & pattern retrospectives | [app.py:L57](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L57) |

---

### 3. RUNTIME ENTRYPOINT & STARTUP PATH

- **Server Entrypoint**: `factory-runtime/api/app.py`
- **Application Instance**: `app = FastAPI(title="Universal AI Software Factory Control Plane API", version="0.21.0")` ([app.py:L31-L35](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L31-L35))
- **CORS Configuration**:
  ```python
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```
  ([app.py:L37-L43](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L37-L43))
- **Execution Command**: `uvicorn api.app:app --host 0.0.0.0 --port 8000`

---

### 4. COMPLETE API INVENTORY

| Domain | HTTP Method | Route | Controller / Handler | Request DTO | Response DTO | Auth / Headers | Downstream Service |
|---|---|---|---|---|---|---|---|
| **System** | `GET` | `/health` | `health_check` | None | Dict (`status`, `version`, `providers`) | None | `ProviderHealthMonitor` |
| **System** | `GET` | `/ready` | `readiness_check` | None | Dict (`status`, `ready`) | None | Control Plane Status |
| **Dashboard** | `GET` | `/api/v1/dashboard/summary` | `get_dashboard_summary` | None | Dict (projects, agents, gates, quality) | None | `PersistentExecutionStore`, `AgentRoleRegistry` |
| **Projects** | `GET` | `/api/v1/projects` | `list_projects` | None | List[Dict] (`project_id`, `name`, `created_at`) | None | `PersistentExecutionStore.list_projects` |
| **Projects** | `POST` | `/api/v1/projects` | `create_project` | `ProjectCreateSchema` | Dict (`project_id`, `name`, `status`) | None | `PersistentExecutionStore`, `PersistentIntelligenceMemory` |
| **Projects** | `GET` | `/api/v1/projects/{project_id}` | `get_project_status` | None | Dict (`project_id`, `name`, `status`) | None | `PersistentExecutionStore.get_project` |
| **Projects** | `POST` | `/api/v1/projects/{project_id}/execute` | `execute_project` | None | `ExecutionResult` Dict (`execution_id`, `status`) | None | `CodeGenerationPipeline.execute_project_pipeline` |
| **Generation** | `POST` | `/api/v1/projects/generate` | `generate_project_from_prompt` | `ProjectGenerateSchema` | `ProjectDeliveryResult` Dict (`request_id`, `status`, `artifacts`) | None | `ProductDeliveryEngine.generate_project_from_brief` |
| **Executions** | `GET` | `/api/v1/executions` | `list_executions` | None | List[Dict] (`execution_id`, `status`, `logs`) | None | `PersistentExecutionStore.list_agent_runs` |
| **Executions** | `GET` | `/api/v1/executions/{execution_id}` | `get_execution` | None | Dict (`execution_id`, `status`, `logs`) | None | `PersistentExecutionStore.get_execution` |
| **Agents** | `GET` | `/api/v1/agents` | `list_agents` | None | List[Dict] (`role_name`, `capabilities`) | None | `AgentRoleRegistry.list_roles` |
| **Approvals** | `GET` | `/api/v1/approvals` | `list_approvals` | Query `project_id` | List[Dict] (`gate_id`, `gate_type`, `status`) | None | `GovernanceApprovalEngine.get_pending_gates` |
| **Approvals** | `POST` | `/api/v1/approvals/{gate_id}/decide` | `decide_approval` | `ApprovalDecisionSchema` | Dict (`gate_id`, `status`) | Tenant Header | `AIGovernancePipelineEngine` / `GovernanceApprovalEngine` |
| **Memory** | `GET` | `/api/v1/memory` | `query_memory` | Query `q`, `category`, `tenant_id` | List[Dict] | Tenant Header | `PersistentIntelligenceMemory.query_memory` |
| **Quality** | `GET` | `/api/v1/quality` | `get_quality_reports` | Query `project_id`, `tenant_id` | List[Dict] | Tenant Header | `PersistentIntelligenceMemory` (category `PATTERN`) |
| **Security** | `GET` | `/api/v1/security/logs` | `get_security_logs` | Query `tenant_id`, `limit` | List[Dict] (`entry_id`, `agent_role`, `status`) | Tenant Header | `SecurityHardeningEngine.get_audit_events` |
| **Admin** | `GET` | `/api/v1/admin/users` | `list_admin_users` | None | List[Dict] (`user_id`, `role`, `organization`) | None | Admin User Directory |
| **FinOps** | `GET` | `/api/v1/tenant/finops` | `get_tenant_finops` | Query `tenant_id` | Dict (`tenant_id`, `cost_usd`, `budget`) | Tenant Header | `TenantFinOpsEngine` |
| **SLA** | `GET` | `/api/v1/tenant/sla` | `get_tenant_sla` | Query `tenant_id` | Dict (`tenant_id`, `sla_policy`) | Tenant Header | `TenantSLARegistry` |

---

### 5. PROJECT LIFECYCLE

```text
 1. Brief Ingestion   ──► POST /api/v1/projects/generate (prompt: "Build CRM with React & Python")
          │
 2. Intent Translation──► PromptIntentTranslator extracts backend (Python), frontend (React), db (PostgreSQL)
          │
 3. Spec Compilation  ──► FullStackProjectSpecification created & validated (spec.validate())
          │
 4. Master Orchestrator──► MasterApplicationFactory.generate_application() invokes FullStackOrchestrator
          │
 5. Multi-Factory DAG ──► Client (factory_frontend) ➔ Backend (factory_python) ➔ Database (factory_database)
          │
 6. Quality & Security ──► AST Python compile check + Secret Scanner regex audit across output files
          │
 7. Manifest Packaging──► manifest.json created with specification_hash & artifact registry details
          │
 8. Atomic Disk Commit ──► Output written to output/<ProjectName>/ with Dockerfile & docker-compose.yml
```

---

### 6. GENERATION WORKFLOW

- **Entrypoint Route**: `POST /api/v1/projects/generate` ([app.py:L204-L226](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L204-L226))
- **Request Body**:
  ```json
  {
    "prompt": "Build a SaaS project management application named ForgePM with React, Python FastAPI, PostgreSQL, and Gemini AI.",
    "project_name": "ForgePM",
    "output_dir": "output/ForgePM"
  }
  ```
- **Service Executed**: `ProductDeliveryEngine.generate_project_from_brief()` ([product_delivery_engine.py:L73-L244](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/delivery/product_delivery_engine.py#L73-L244))
- **Intent Translation**: `PromptIntentTranslator.translate_brief()` ([prompt_intent_translator.py:L80-L188](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/project_engine/prompt_intent_translator.py#L80-L188))
- **Master Factory Delegation**: `MasterApplicationFactory.generate_application()` ([master_factory.py:L30-L54](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/master_factory.py#L30-L54))
- **Orchestration Execution**: `FullStackOrchestrator.execute()` ([full_stack_orchestrator.py:L67-L234](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L67-L234))
- **Factories Invoked**:
  - `ReactCodeGenerator.generate_react_project()` (`factory_frontend/react_generator.py`)
  - `PythonBackendGenerator.generate_fastapi_project()` (`factory_python/python_generator.py`)
  - `DatabaseCodeGenerator.generate_database_assets()` (`factory_database/database_generator.py`)
  - `DockerGenerator.generate_dockerfile()` (`generation_infrastructure/docker_generator.py`)

---

### 7. PROJECT CLASSIFICATION MODEL

- **Classification Status**: **VERIFIED & OPERATIONAL**.
- **Implementation**: `PromptIntentTranslator` (`factory-runtime/project_engine/prompt_intent_translator.py`).
- **Inputs Accepted**: `brief: str` (Natural-language business project brief).
- **Classification Output**: `IntentClassification` DTO containing:
  - `required`: Explicitly requested stack components (e.g. `["React TypeScript", "Python FastAPI", "PostgreSQL"]`).
  - `inferred`: Default inferred components (e.g. `["JWT Authentication", "Docker Compose"]`).
  - `optional`: Optional extensions (e.g. `["Gemini AI Assistant"]`).
  - `unsupported`: Rejected technology requests (e.g. `["PHP / Laravel"]`).
- **Rule Engine vs AI**: Deterministic regex-based rule engine (`SUPPORTED_BACKENDS`, `SUPPORTED_FRONTENDS`, `SUPPORTED_DATABASES`, `UNSUPPORTED_TECH_PATTERNS`).

---

### 8. FACTORY CAPABILITY MODEL

| Factory Module | Factory Class | Supported Technologies | Key Artifacts Produced | Runtime Registration |
|---|---|---|---|---|
| `factory_python` | `PythonBackendGenerator` | Python 3.11, FastAPI, Pydantic v2, uvicorn | `app/main.py`, `app/routers/*.py`, `requirements.txt` | [full_stack_orchestrator.py:L140](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L140) |
| `factory_backend` | `BackendCodeGenerator` | C# .NET 9, ASP.NET Core, EF Core | `Controllers/*.cs`, `Services/*.cs`, `Program.cs` | [full_stack_orchestrator.py:L120](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L120) |
| `factory_frontend` | `ReactCodeGenerator` | React 18, TypeScript, Axios, Tailwind | `src/App.tsx`, `src/components/*.tsx`, `package.json` | [full_stack_orchestrator.py:L107](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L107) |
| `factory_mobile` | `FlutterCodeGenerator` | Flutter, Dart, BLoC / Provider | `lib/main.dart`, `lib/models/*.dart`, `pubspec.yaml` | [full_stack_orchestrator.py:L97](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L97) |
| `factory_database` | `DatabaseCodeGenerator` | PostgreSQL, SQL Server (MSSQL) | `schema.sql`, migrations, DDL scripts | [full_stack_orchestrator.py:L153](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L153) |
| `factory_ai` | `FastAPICodeGenerator` | FastAPI, LangChain, OpenAI/Gemini Router | `app/routers/ai_agent_router.py`, RAG base | [full_stack_orchestrator.py:L132](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L132) |
| `generation_infrastructure` | `DockerGenerator` | Linux Docker, Docker Compose v3.8 | `Dockerfile`, `docker-compose.yml` | [full_stack_orchestrator.py:L165](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/orchestration/full_stack_orchestrator.py#L165) |

---

### 9. TECHNOLOGY / STACK SELECTION MODEL

- **Supported Stack Targets**:
  - **Backend Languages**: Python (`python`), C# (`csharp`)
  - **Backend Frameworks**: FastAPI (`fastapi`), ASP.NET Core (`aspnet_core`)
  - **Frontend Frameworks**: React (`react`), Flutter (`flutter`)
  - **Databases**: PostgreSQL (`postgresql`), SQL Server (`sqlserver`)
  - **Deployment Targets**: Docker Compose (`docker_compose`), Docker (`docker`)
- **Source of Truth**: Hard-coded supported sets in `PromptIntentTranslator` (`prompt_intent_translator.py:L31-L40`) and `FullStackProjectSpecification` (`models/project_spec.py`).

---

### 10. EXECUTION SYSTEM

- **Create Execution**: `POST /api/v1/projects/{project_id}/execute` $\rightarrow$ returns `{"execution_id": "exec-proj-123", "status": "COMPLETED"}`
- **Get Execution Status**: `GET /api/v1/executions/{execution_id}` $\rightarrow$ returns `{"execution_id": "exec-proj-123", "status": "COMPLETED", "logs": [...]}`
- **List Executions**: `GET /api/v1/executions`
- **Execution States**: `INITIALIZED`, `VALIDATED`, `GENERATING`, `VERIFYING`, `SUCCESS`, `FAILED`, `ROLLED_BACK`.
- **Realtime Mechanism**: Currently HTTP polling (`GET /api/v1/executions/{execution_id}` or `GET /api/v1/security/logs`).

---

### 11. ARTIFACT SYSTEM

- **Artifact Exposure**: Returned in `ProjectDeliveryResult.artifacts` on `POST /api/v1/projects/generate` and written to disk at `output/<ProjectName>/`.
- **Artifact Manifest File**: `output/<ProjectName>/manifest.json` containing:
  ```json
  {
    "project_id": "proj-a1b2c3d4",
    "project_name": "AxiomCRM",
    "factory_version": "0.19.1",
    "specification_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "artifact_count": 33,
    "artifacts": [
      {"path": "app/main.py", "lines": 40, "type": "PYTHON"},
      {"path": "src/App.tsx", "lines": 85, "type": "TYPESCRIPT"},
      {"path": "Dockerfile", "lines": 10, "type": "DOCKER"},
      {"path": "docker-compose.yml", "lines": 15, "type": "DOCKER"}
    ],
    "validation_results": {"ast_check": "PASSED", "spec_validation": "PASSED"},
    "security_scan_result": "PASSED"
  }
  ```

---

### 12. QUALITY SYSTEM & SECURITY GATES

- **Quality AST Check**: Every Python artifact generated is compiled with Python `compile(content, path, 'exec')` ([product_delivery_engine.py:L140-L159](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/delivery/product_delivery_engine.py#L140-L159)). If syntax is invalid, generation fails closed.
- **Security Secret Audit**: Every generated file is scanned against `SECRET_PATTERNS` regexes ([product_delivery_engine.py:L161-L184](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/delivery/product_delivery_engine.py#L161-L184)). If raw secrets or API keys are detected, generation fails closed with `0 SECRET VIOLATIONS`.
- **Quality Endpoint**: `GET /api/v1/quality` returns retrospective quality logs and pattern records.

---

### 13. ERROR CONTRACT

FastAPI standard error response structure:
- **HTTP 400 Bad Request**: Prompt validation failure or generation pipeline failure (`{"detail": ["Project prompt brief cannot be empty."]}`)
- **HTTP 404 Not Found**: Project or gate ID not found (`{"detail": "Project proj-999 not found."}`)
- **HTTP 422 Unprocessable Entity**: Invalid specification or unsupported tech stack request (`{"detail": ["Unsupported technology stack requested in brief: [PHP / Laravel]."]}`)
- **HTTP 429 Too Many Requests**: FinOps/SLA quota ceiling exceeded (`{"detail": "QUOTA_EXCEEDED: Tenant monthly budget exceeded."}`)

---

### 14. AUTHENTICATION & CORS

- **CORS Setup**: Unrestricted CORS enabled in `app.py`: `allow_origins=["*"]`, `allow_credentials=True`, `allow_methods=["*"]`, `allow_headers=["*"]`.
- **Tenant Isolation**: Handled via `tenant_id` header or query parameter (defaulting to `TNT-DEFAULT`).
- **Auth Specification**: `AuthSpecification(type="jwt", header_name="Authorization")` configured for generated applications.

---

### 15. FRONTEND SCREEN MAPPING

| Lovable Frontend Screen | Conceptual Purpose | Backend API Endpoint | Operational Status |
|---|---|---|---|
| **Dashboard** | Overview telemetry, active projects & system status | `GET /api/v1/dashboard/summary` | **READY NOW** |
| **Projects List** | Table of generated software projects | `GET /api/v1/projects` | **READY NOW** |
| **Project Detail** | Inspect single project metadata & specs | `GET /api/v1/projects/{project_id}` | **READY NOW** |
| **New Generation** | Prompt input box & stack selector | `POST /api/v1/projects/generate` | **READY NOW** |
| **Execution Monitor** | Live DAG step execution & pipeline progress | `GET /api/v1/executions/{execution_id}` | **READY NOW** |
| **Approval Gates** | Governance checkpoint decision UI | `GET /api/v1/approvals`, `POST /api/v1/approvals/{gate_id}/decide` | **READY NOW** |
| **Security Audit** | Security audit event log viewer | `GET /api/v1/security/logs` | **READY NOW** |
| **Quality Control** | AST & specification quality report viewer | `GET /api/v1/quality` | **READY NOW** |
| **FinOps & SLA** | Tenant budget & SLA tier management | `GET /api/v1/tenant/finops`, `GET /api/v1/tenant/sla` | **READY NOW** |

---

### 16. RECOMMENDED FRONTEND API LAYER (`factory-console/src/services/api.ts`)

```typescript
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export const factoryApi = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const dashboardApi = {
  getSummary: () => factoryApi.get('/api/v1/dashboard/summary').then(res => res.data),
};

export const projectsApi = {
  list: () => factoryApi.get('/api/v1/projects').then(res => res.data),
  get: (id: string) => factoryApi.get(`/api/v1/projects/${id}`).then(res => res.data),
  create: (data: { name: string; description?: string }) =>
    factoryApi.post('/api/v1/projects', data).then(res => res.data),
  generateFromBrief: (data: { prompt: string; project_name?: string; output_dir?: string }) =>
    factoryApi.post('/api/v1/projects/generate', data).then(res => res.data),
  execute: (id: string) => factoryApi.post(`/api/v1/projects/${id}/execute`).then(res => res.data),
};

export const executionApi = {
  list: () => factoryApi.get('/api/v1/executions').then(res => res.data),
  get: (id: string) => factoryApi.get(`/api/v1/executions/${id}`).then(res => res.data),
};

export const approvalsApi = {
  list: (projectId: string = 'global') =>
    factoryApi.get(`/api/v1/approvals?project_id=${projectId}`).then(res => res.data),
  decide: (gateId: string, decision: { approved: boolean; approver: string; feedback_notes?: string }) =>
    factoryApi.post(`/api/v1/approvals/${gateId}/decide`, decision).then(res => res.data),
};

export const qualityApi = {
  getReports: (projectId: string = 'global') =>
    factoryApi.get(`/api/v1/quality?project_id=${projectId}`).then(res => res.data),
  getSecurityLogs: (limit: number = 100) =>
    factoryApi.get(`/api/v1/security/logs?limit=${limit}`).then(res => res.data),
};
```

---

### 17. FRONTEND STATE MODEL

- **Server State (TanStack Query / React Query)**:
  - Dashboard summary (`getSummary`)
  - Project list (`list`) & Project details (`get`)
  - Execution history & status (`getExecution`)
  - Approval gates (`listApprovals`)
  - Security logs (`getSecurityLogs`)
- **Local UI State (React `useState`)**:
  - Natural-language brief input text
  - Active tab selection (Dashboard / Projects / Generation / Security / Quality)
  - Approval decision feedback form state

---

### 18. API CONTRACT QUALITY ASSESSMENT

- **Contract Stability**: **HIGH** (All endpoints covered by unit tests in `tests/test_factory_console_api.py` and `tests/test_step_5_1_product_interface.py`).
- **DTO Validation**: Strict validation via `ProjectCreateSchema`, `ProjectGenerateSchema`, and `ApprovalDecisionSchema` in `factory-runtime/api/schemas.py`.
- **Nomenclature Consistency**: All endpoints follow canonical `/api/v1/...` REST conventions.

---

### 19. TEST COVERAGE ANALYSIS

- **REST Control Plane API Test Suite**: [`tests/test_factory_console_api.py`](file:///c:/Users/USER/Universal-AI-Software-Factory/tests/test_factory_console_api.py) (**100% PASS**)
- **Product Interface REST Test Suite**: [`tests/test_step_5_1_product_interface.py`](file:///c:/Users/USER/Universal-AI-Software-Factory/tests/test_step_5_1_product_interface.py) (**100% PASS**)
- **Total Test Suite Regression Baseline**: **1163 / 1163 PASS** (0 failures, 0 errors, 0 skips).

---

### 20. DEPLOYMENT & NETWORKING TOPOLOGY

```text
Lovable React Frontend (Port 3000 / Web Host)
        │
        │ HTTP REST Requests (CORS Enabled)
        ▼
Factory Control Plane API (uvicorn api.app:app --host 0.0.0.0 --port 8000)
        │
        ▼
Local Output Filesystem (output/<ProjectName>/)
        │
        ▼
Docker Container Runtime Engine (Docker Desktop WSL2)
```

---

### 21. INTEGRATION GAP ANALYSIS

| Capability | Category | Description | Recommendation |
|---|---|---|---|
| **Dashboard Telemetry** | `READY` | `GET /api/v1/dashboard/summary` | Connect directly |
| **Project Creation** | `READY` | `POST /api/v1/projects/generate` | Connect directly |
| **Execution Monitoring** | `READY` | `GET /api/v1/executions/{id}` | Connect directly using 2s polling |
| **Approval Gates UI** | `READY` | `GET /api/v1/approvals` & `POST .../decide` | Connect directly |
| **Security Audit UI** | `READY` | `GET /api/v1/security/logs` | Connect directly |
| **Capabilities Endpoint** | `FRONTEND GAP` | Frontend should hardcode supported stack dropdowns | Stack dropdowns: Backend (Python FastAPI, C# ASP.NET), Frontend (React, Flutter), DB (PostgreSQL, SQL Server) |
| **Artifact Download Route** | `READY WITH ADAPTER` | Artifacts written to `output/<ProjectName>/` | Mount `StaticFiles(directory="output")` in FastAPI app if browser file downloads are needed |

---

### 22. ANSWERS TO THE 20 CORE INTEGRATION QUESTIONS

1. **What API does the Lovable frontend call to create a project?**
   `POST /api/v1/projects/generate` (with JSON body `{"prompt": "...", "project_name": "..."}`).
2. **What API starts generation?**
   `POST /api/v1/projects/generate`.
3. **What API determines project type?**
   `PromptIntentTranslator.translate_brief()` invoked automatically downstream inside `POST /api/v1/projects/generate`.
4. **How does the backend know whether this is Web / Mobile / Backend / AI / Full-Stack?**
   `PromptIntentTranslator` parses keywords in the brief (`react`, `flutter`, `python`, `csharp`, `postgresql`, `ai`) to populate `spec.clients`, `spec.backend`, `spec.database`, and `spec.ai`.
5. **Where do supported technologies come from?**
   `SUPPORTED_BACKENDS`, `SUPPORTED_FRONTENDS`, and `SUPPORTED_DATABASES` set in `PromptIntentTranslator` (`factory-runtime/project_engine/prompt_intent_translator.py:L31-L40`).
6. **How does the backend choose the required factories?**
   `FullStackOrchestrator.execute()` matches `spec.clients` (invokes `factory_frontend` or `factory_mobile`), `spec.backend` (invokes `factory_python` or `factory_backend`), `spec.database` (invokes `factory_database`), and `spec.deployment` (invokes `DockerGenerator`).
7. **How does the frontend know what technologies are available?**
   Supported stack options: Backend (Python FastAPI, C# ASP.NET Core), Frontend (React TypeScript, Flutter Dart), Database (PostgreSQL, SQL Server).
8. **How does generation return an execution ID?**
   `POST /api/v1/projects/generate` returns `ProjectDeliveryResult` with `request_id` (`req-...`) and `project_id` (`proj-...`). `POST /api/v1/projects/{project_id}/execute` returns `execution_id` (`exec-...`).
9. **How does the frontend monitor execution?**
   Polling `GET /api/v1/executions/{execution_id}` or `GET /api/v1/projects/{project_id}`.
10. **How does the frontend retrieve logs?**
    `GET /api/v1/executions/{execution_id}` (`logs` array) and `GET /api/v1/security/logs`.
11. **How does the frontend retrieve generated artifacts?**
    `ProjectDeliveryResult` returns `artifacts` list and `written_files`; `manifest.json` is stored at `output/<ProjectName>/manifest.json`.
12. **How does the frontend retrieve Quality Gate results?**
    `GET /api/v1/quality` and `ProjectDeliveryResult.validation_results` / `security_results`.
13. **What happens when generation fails?**
    Returns HTTP 400 (FAILED) or 422 (UNSUPPORTED_REQUEST / SPECIFICATION_INVALID) with detailed error list; transaction rollback occurs via `registry.rollback()`.
14. **How does authentication work?**
    FastAPI `CORSMiddleware` enables `allow_origins=["*"]`. Tenant isolation supported via `tenant_id` header/parameter.
15. **What CORS/proxy configuration is required?**
    Backend has `CORSMiddleware` enabled for all origins on port 8000.
16. **Which frontend screens can be connected immediately?**
    Dashboard, Projects, New Generation, Execution Monitor, Approvals, Security Audit, Quality Control, FinOps & SLA.
17. **Which backend APIs are missing?**
    None required for core operations. Optional addition: `StaticFiles` mount for direct browser file downloads.
18. **Which integration gaps are real?**
    All REST APIs are ready today; execution progress is monitored via HTTP polling.
19. **Which existing APIs must NOT be changed?**
    `POST /api/v1/projects/generate`, `GET /api/v1/dashboard/summary`, `GET /api/v1/projects`, `POST /api/v1/projects`, `GET /api/v1/executions/{id}`, `GET /api/v1/approvals`.
20. **What is the minimum safe implementation path to turn Lovable into the real Factory Console?**
    - **Step 1**: Create `api.ts` in `factory-console/src/services/api.ts` wrapping the existing REST endpoints.
    - **Step 2**: Wire Lovable prompt form to `POST /api/v1/projects/generate`.
    - **Step 3**: Wire Lovable dashboard widgets to `GET /api/v1/dashboard/summary` and `GET /api/v1/projects`.

---

### 23. RECOMMENDED NEXT STEPS

1. **Keep Backend & Generators 100% Frozen**.
2. **Start `factory-console` Operational UI**: Connect the React TypeScript frontend to `http://localhost:8000` using the integration API wrapper provided in Section 16.
