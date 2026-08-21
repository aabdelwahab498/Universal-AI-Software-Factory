# LOVABLE FACTORY API CONTRACT
## Universal AI Software Factory v1.0.0 — Frontend Integration Contract

---

### 1. EXACT API CONTRACT INVENTORY

#### 1.1 `GET /health`
- **Source**: `factory-runtime/api/app.py` ([app.py:L84-L104](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L84-L104))
- **HTTP Method**: `GET`
- **Exact URL**: `/health`
- **Request DTO**: `None`
- **Response DTO**: Dict / `HealthCheckResponse`
- **Response JSON**:
  ```json
  {
    "status": "healthy",
    "version": "0.21.0",
    "timestamp": 1771500000.0,
    "runtime": "Factory Control Plane v0.21.0",
    "dependencies": {
      "persistent_store": "OPERATIONAL",
      "intelligence_memory": "OPERATIONAL",
      "security_engine": "OPERATIONAL"
    },
    "providers": {
      "openai": "HEALTHY",
      "gemini": "HEALTHY"
    }
  }
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.2 `GET /ready`
- **Source**: `factory-runtime/api/app.py` ([app.py:L107-L114](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L107-L114))
- **HTTP Method**: `GET`
- **Exact URL**: `/ready`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  {
    "status": "READY",
    "ready": true,
    "timestamp": 1771500000.0,
    "control_plane": "OPERATIONAL"
  }
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.3 `GET /api/v1/dashboard/summary`
- **Source**: `factory-runtime/api/app.py` ([app.py:L117-L132](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L117-L132))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/dashboard/summary`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  {
    "total_projects": 5,
    "total_agent_roles": 6,
    "pending_approval_gates": 0,
    "system_status": "OPERATIONAL",
    "overall_quality_avg": 92.5,
    "llm_token_usage_total": 142050,
    "estimated_llm_cost_usd": 0.042,
    "timestamp": 1771500000.0
  }
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.4 `GET /api/v1/projects`
- **Source**: `factory-runtime/api/app.py` ([app.py:L135-L144](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L135-L144))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/projects`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  [
    {
      "project_id": "proj-a1b2c3d4",
      "name": "AxiomCRM",
      "description": "Enterprise CRM platform with React TypeScript and Python FastAPI",
      "created_at": 1771500000.0
    }
  ]
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.5 `POST /api/v1/projects`
- **Source**: `factory-runtime/api/app.py` ([app.py:L148-L168](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L148-L168))
- **HTTP Method**: `POST`
- **Exact URL**: `/api/v1/projects`
- **Request DTO**: `ProjectCreateSchema` ([schemas.py:L11-L17](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/schemas.py#L11-L17))
- **Required Fields**: `name: str`
- **Optional Fields**: `project_id: str`, `description: str`, `requirements: str`, `vision: str`, `domain: str`
- **Request JSON**:
  ```json
  {
    "name": "AxiomCRM",
    "project_id": "proj-a1b2c3d4",
    "description": "Enterprise CRM platform",
    "requirements": "React TypeScript frontend, Python FastAPI backend, PostgreSQL database"
  }
  ```
- **Response JSON**:
  ```json
  {
    "project_id": "proj-a1b2c3d4",
    "name": "AxiomCRM",
    "status": "CREATED"
  }
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.6 `GET /api/v1/projects/{project_id}`
- **Source**: `factory-runtime/api/app.py` ([app.py:L171-L178](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L171-L178))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/projects/{project_id}`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  {
    "project_id": "proj-a1b2c3d4",
    "name": "AxiomCRM",
    "vision": "Enterprise CRM platform",
    "domain": "Enterprise SaaS",
    "status": "CREATED",
    "created_at": 1771500000.0,
    "tenant_id": "TNT-DEFAULT"
  }
  ```
- **HTTP Status Codes**: `200 OK`, `404 Not Found` (`{"detail": "Project proj-999 not found."}`)
- **Authentication**: None

---

#### 1.7 `POST /api/v1/projects/{project_id}/execute`
- **Source**: `factory-runtime/api/app.py` ([app.py:L181-L199](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L181-L199))
- **HTTP Method**: `POST`
- **Exact URL**: `/api/v1/projects/{project_id}/execute`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  {
    "project_name": "AxiomCRM",
    "state": "SUCCESS",
    "execution_id": "exec-proj-a1b2c3d4",
    "status": "COMPLETED",
    "verified_targets": ["python_backend", "react_client", "database_scripts"],
    "duration_seconds": 1.45,
    "written_files": ["app/main.py", "src/App.tsx", "schema.sql"]
  }
  ```
- **HTTP Status Codes**: `200 OK`
- **Authentication**: None

---

#### 1.8 `POST /api/v1/projects/generate`
- **Source**: `factory-runtime/api/app.py` ([app.py:L204-L226](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L204-L226))
- **HTTP Method**: `POST`
- **Exact URL**: `/api/v1/projects/generate`
- **Request DTO**: `ProjectGenerateSchema` ([schemas.py:L19-L22](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/schemas.py#L19-L22))
- **Required Fields**: `prompt: str`
- **Optional Fields**: `project_name: str`, `output_dir: str`
- **Request JSON**:
  ```json
  {
    "prompt": "Build an enterprise CRM application named AxiomCRM with React TypeScript frontend, Python FastAPI backend, PostgreSQL database, JWT authentication, and Gemini AI assistant.",
    "project_name": "AxiomCRM",
    "output_dir": "output/AxiomCRM"
  }
  ```
- **Response DTO**: `ProjectDeliveryResult.to_dict()` ([product_delivery_engine.py:L40-L59](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/delivery/product_delivery_engine.py#L40-L59))
- **Response JSON**:
  ```json
  {
    "request_id": "req-8f4b2a9c1e0d",
    "project_id": "proj-3d9a1f2b",
    "project_name": "AxiomCRM",
    "status": "COMPLETED",
    "specification": {
      "project_name": "AxiomCRM",
      "description": "Enterprise CRM application",
      "backend": {"language": "python", "framework": "fastapi", "port": 8000},
      "clients": [{"platform": "web", "framework": "react", "language": "typescript"}],
      "database": {"engine": "postgresql", "orm": "sqlalchemy"}
    },
    "output_directory": "C:\\Users\\USER\\Universal-AI-Software-Factory\\output\\AxiomCRM",
    "written_files": [
      "app/main.py",
      "app/routers/ai_agent_router.py",
      "src/App.tsx",
      "schema.sql",
      "Dockerfile",
      "docker-compose.yml"
    ],
    "artifacts": [
      {"path": "app/main.py", "lines": 40, "type": "PYTHON"},
      {"path": "src/App.tsx", "lines": 85, "type": "TYPESCRIPT"},
      {"path": "schema.sql", "lines": 55, "type": "SQL"},
      {"path": "Dockerfile", "lines": 10, "type": "DOCKER"},
      {"path": "docker-compose.yml", "lines": 15, "type": "DOCKER"}
    ],
    "validation_results": {
      "ast_check": "PASSED",
      "spec_validation": "PASSED"
    },
    "security_results": {
      "secret_scan": "PASSED",
      "secrets_detected": 0
    },
    "packaging_status": {
      "status": "PACKAGING_PROVEN",
      "docker_runtime": "DOCKER_RUNTIME_UNVERIFIED"
    },
    "errors": [],
    "timestamp": 1771500000.0
  }
  ```
- **HTTP Status Codes**:
  - `200 OK`: Successful generation (`status: "COMPLETED"`)
  - `400 Bad Request`: Empty prompt or execution failure (`status: "FAILED"`)
  - `422 Unprocessable Entity`: Invalid specification or unsupported tech stack request (`status: "SPECIFICATION_INVALID"` or `status: "UNSUPPORTED_REQUEST"`)

---

#### 1.9 `GET /api/v1/executions`
- **Source**: `factory-runtime/api/app.py` ([app.py:L229-L237](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L229-L237))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/executions`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  [
    {
      "run_id": "run-001",
      "execution_id": "exec-proj-a1b2c3d4",
      "agent_name": "backend_engineer",
      "input_payload": {"task": "generate_fastapi_backend"},
      "output_payload": {"written_files": ["app/main.py"]},
      "status": "COMPLETED",
      "latency_seconds": 0.45,
      "created_at": 1771500000.0,
      "tenant_id": "TNT-DEFAULT"
    }
  ]
  ```
- **HTTP Status Codes**: `200 OK`

---

#### 1.10 `GET /api/v1/executions/{execution_id}`
- **Source**: `factory-runtime/api/app.py` ([app.py:L240-L245](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L240-L245))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/executions/{execution_id}`
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  {
    "execution_id": "exec-proj-a1b2c3d4",
    "project_id": "proj-a1b2c3d4",
    "status": "COMPLETED",
    "logs": [
      "Pipeline executed successfully",
      "AST syntax verification passed",
      "Secret audit passed (0 violations)"
    ],
    "started_at": 1771500000.0,
    "completed_at": 1771500002.0,
    "tenant_id": "TNT-DEFAULT"
  }
  ```
- **HTTP Status Codes**: `200 OK`

---

#### 1.11 `GET /api/v1/approvals`
- **Source**: `factory-runtime/api/app.py` ([app.py:L255-L258](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L255-L258))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/approvals`
- **Query Parameters**: `project_id` (default: `"global"`)
- **Request DTO**: `None`
- **Response JSON**:
  ```json
  [
    {
      "gate_id": "gate-1a2b3c",
      "project_id": "proj-a1b2c3d4",
      "gate_type": "SECURITY",
      "title": "API Security Review",
      "description": "Review OAuth logic",
      "status": "PENDING",
      "approver": null,
      "feedback_notes": null,
      "created_at": 1771500000.0
    }
  ]
  ```
- **HTTP Status Codes**: `200 OK`

---

#### 1.12 `POST /api/v1/approvals/{gate_id}/decide`
- **Source**: `factory-runtime/api/app.py` ([app.py:L261-L285](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L261-L285))
- **HTTP Method**: `POST`
- **Exact URL**: `/api/v1/approvals/{gate_id}/decide`
- **Request DTO**: `ApprovalDecisionSchema` ([schemas.py:L35-L39](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/schemas.py#L35-L39))
- **Required Fields**: `approved: bool`
- **Optional Fields**: `approver: str` (default: `"Founder"`), `feedback_notes: str`, `tenant_id: str`
- **Request JSON**:
  ```json
  {
    "approved": true,
    "approver": "Founder Admin",
    "feedback_notes": "Security architecture approved for production release.",
    "tenant_id": "TNT-DEFAULT"
  }
  ```
- **Response JSON**:
  ```json
  {
    "gate_id": "gate-1a2b3c",
    "project_id": "proj-a1b2c3d4",
    "gate_type": "SECURITY",
    "status": "APPROVED",
    "approver": "Founder Admin",
    "feedback_notes": "Security architecture approved for production release.",
    "decided_at": 1771500005.0
  }
  ```
- **HTTP Status Codes**:
  - `200 OK`: Decision submitted successfully
  - `404 Not Found`: Gate ID not found
  - `403 Forbidden`: Cross-tenant access denied
  - `429 Too Many Requests`: Rate limit or quota exceeded

---

#### 1.13 `GET /api/v1/quality`
- **Source**: `factory-runtime/api/app.py` ([app.py:L293-L296](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L293-L296))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/quality`
- **Query Parameters**: `project_id` (default: `"global"`), `tenant_id` (optional)
- **Response JSON**:
  ```json
  [
    {
      "retrospective_id": "retro-001",
      "project_id": "global",
      "quality_score": 92.5,
      "ast_syntax_pass_rate": 100.0,
      "secret_violation_count": 0,
      "findings": [
        "FastAPI routes correctly structured with Pydantic schemas",
        "React TypeScript components compile without syntax errors"
      ]
    }
  ]
  ```
- **HTTP Status Codes**: `200 OK`

---

#### 1.14 `GET /api/v1/security/logs`
- **Source**: `factory-runtime/api/app.py` ([app.py:L299-L314](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L299-L314))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/security/logs`
- **Query Parameters**: `tenant_id` (optional), `limit` (default: `100`)
- **Response JSON**:
  ```json
  [
    {
      "entry_id": "sec-001",
      "agent_role": "backend_engineer",
      "action": "create_file",
      "resource": "app/main.py",
      "status": "ALLOWED",
      "timestamp": 1771499700.0,
      "tenant_id": "TNT-DEFAULT"
    }
  ]
  ```
- **HTTP Status Codes**: `200 OK`

---

#### 1.15 `GET /api/v1/tenant/finops`
- **Source**: `factory-runtime/api/app.py` ([app.py:L346-L352](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L346-L352))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/tenant/finops`
- **Query Parameters**: `tenant_id` (default: `"TNT-DEFAULT"`)
- **Response JSON**:
  ```json
  {
    "tenant_id": "TNT-DEFAULT",
    "total_requests": 14,
    "total_input_tokens": 102000,
    "total_output_tokens": 40050,
    "total_tokens": 142050,
    "accumulated_cost_usd": 0.042,
    "monthly_budget_usd": 100.0,
    "hard_ceiling_usd": 100.0,
    "budget_remaining_usd": 99.958,
    "budget_decision": "ALLOWED",
    "currency": "USD"
  }
  ```
- **HTTP Status Codes**: `200 OK`, `400 Bad Request` (Invalid tenant ID)

---

#### 1.16 `GET /api/v1/tenant/sla`
- **Source**: `factory-runtime/api/app.py` ([app.py:L325-L332](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/api/app.py#L325-L332))
- **HTTP Method**: `GET`
- **Exact URL**: `/api/v1/tenant/sla`
- **Query Parameters**: `tenant_id` (default: `"TNT-DEFAULT"`)
- **Response JSON**:
  ```json
  {
    "tenant_id": "TNT-DEFAULT",
    "sla_policy": {
      "tier": "ENTERPRISE",
      "requests_per_window": 1000,
      "window_seconds": 60.0,
      "executions_per_window": 500,
      "max_concurrent_executions": 50,
      "queue_priority_boost": 10,
      "max_execution_timeout": 300.0,
      "max_cost_per_window": 50.0,
      "policy_version": "v1.0"
    }
  }
  ```
- **HTTP Status Codes**: `200 OK`, `400 Bad Request`

---

### 2. GENERATION CONTRACT (`POST /api/v1/projects/generate`)

#### Pipeline Trace
```text
HTTP POST /api/v1/projects/generate (ProjectGenerateSchema)
                 │
                 ▼
  generate_project_from_prompt() [app.py:L205]
                 │
                 ▼
 ProductDeliveryEngine.generate_project_from_brief() [product_delivery_engine.py:L73]
                 │
                 ▼
 PromptIntentTranslator.translate_brief() [prompt_intent_translator.py:L79]
                 │
                 ▼
 MasterApplicationFactory.generate_application() [master_factory.py:L30]
                 │
                 ▼
 FullStackOrchestrator.execute() [full_stack_orchestrator.py:L67]
                 │
 ┌───────────────┼───────────────┬───────────────┐
 ▼               ▼               ▼               ▼
React Client   Python Backend  PostgreSQL DB  Dockerfile & Compose
(factory_     (factory_python) (factory_      (generation_
frontend)                      database)       infrastructure)
```

#### Exact Request JSON
```json
{
  "prompt": "Build an enterprise CRM application named AxiomCRM with React TypeScript frontend, Python FastAPI backend, PostgreSQL database, JWT authentication, and Gemini AI assistant.",
  "project_name": "AxiomCRM",
  "output_dir": "output/AxiomCRM"
}
```

---

### 3. GENERATION RESPONSE (`POST /api/v1/projects/generate`)

#### Exact Response Fields
- `request_id`: Unique tracking ID string (`req-8f4b2a9c1e0d`)
- `project_id`: Derived project identifier string (`proj-3d9a1f2b`)
- `project_name`: PascalCase project name string (`AxiomCRM`)
- `status`: Generation lifecycle status string (`COMPLETED`, `SPECIFICATION_INVALID`, `UNSUPPORTED_REQUEST`, `FAILED`)
- `specification`: Complete compiled `FullStackProjectSpecification` dictionary
- `output_directory`: Absolute target directory path on disk
- `written_files`: Array of relative output file path strings
- `artifacts`: Array of artifact metadata objects (`path`, `lines`, `type`)
- `validation_results`: Dictionary containing `ast_check: "PASSED"` and `spec_validation: "PASSED"`
- `security_results`: Dictionary containing `secret_scan: "PASSED"` and `secrets_detected: 0`
- `packaging_status`: Dictionary containing `status: "PACKAGING_PROVEN"`
- `errors`: Array of error message strings (empty on success)
- `timestamp`: Generation Unix timestamp float

---

### 4. EXECUTION CONTRACT (`GET /api/v1/executions/{execution_id}`)

#### Response Fields
- `execution_id`: Unique execution identifier (`exec-proj-a1b2c3d4`)
- `project_id`: Parent project identifier (`proj-a1b2c3d4`)
- `status`: Execution state (`QUEUED`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`)
- `logs`: Array of execution log strings (`["Pipeline executed successfully"]`)
- `error_message`: Error detail string (null on success)
- `started_at`: Unix start timestamp float
- `completed_at`: Unix completion timestamp float (null if in progress)
- `tenant_id`: Tenant identity string (`TNT-DEFAULT`)

---

### 5. PROJECT CONTRACT (`GET /api/v1/projects`)

#### Response Model
Array of project summary dictionaries:
```json
[
  {
    "project_id": "proj-a1b2c3d4",
    "name": "AxiomCRM",
    "description": "Enterprise CRM application",
    "created_at": 1771500000.0
  }
]
```

---

### 6. DASHBOARD CONTRACT (`GET /api/v1/dashboard/summary`)

#### Field to Widget Mapping
| Response Field | Datatype | Example Value | Lovable Dashboard Widget |
|---|---|---|---|
| `total_projects` | `integer` | `5` | Total Projects Metric Card |
| `total_agent_roles` | `integer` | `6` | Active AI Agents Metric Card |
| `pending_approval_gates` | `integer` | `0` | Pending Approvals Badge / Card |
| `system_status` | `string` | `"OPERATIONAL"` | System Health Status Pill |
| `overall_quality_avg` | `float` | `92.5` | Quality Score Radial Progress Bar |
| `llm_token_usage_total` | `integer` | `142050` | Token Consumption Counter |
| `estimated_llm_cost_usd` | `float` | `0.042` | FinOps Spend Metric Card ($) |
| `timestamp` | `float` | `1771500000.0` | Last Updated Time Indicator |

---

### 7. QUALITY CONTRACT (`GET /api/v1/quality`)

Returns retrospective quality logs stored in `PersistentIntelligenceMemory`:
```json
[
  {
    "retrospective_id": "retro-001",
    "project_id": "global",
    "quality_score": 92.5,
    "ast_syntax_pass_rate": 100.0,
    "secret_violation_count": 0,
    "findings": [
      "FastAPI routes correctly structured with Pydantic schemas",
      "React TypeScript components compile without syntax errors"
    ]
  }
]
```

---

### 8. APPROVAL CONTRACT

#### `GET /api/v1/approvals?project_id=global`
```json
[
  {
    "gate_id": "gate-1a2b3c",
    "project_id": "proj-a1b2c3d4",
    "gate_type": "SECURITY",
    "title": "API Security Review",
    "description": "Review OAuth logic",
    "status": "PENDING"
  }
]
```

#### `POST /api/v1/approvals/{gate_id}/decide`
```json
// Request
{
  "approved": true,
  "approver": "Founder Admin",
  "feedback_notes": "Security architecture approved for production release."
}

// Response
{
  "gate_id": "gate-1a2b3c",
  "status": "APPROVED",
  "approver": "Founder Admin",
  "decided_at": 1771500005.0
}
```

---

### 9. SECURITY CONTRACT (`GET /api/v1/security/logs`)

```json
[
  {
    "entry_id": "sec-001",
    "agent_role": "backend_engineer",
    "action": "create_file",
    "resource": "app/main.py",
    "status": "ALLOWED",
    "timestamp": 1771499700.0,
    "tenant_id": "TNT-DEFAULT"
  }
]
```

---

### 10. FINOPS & SLA CONTRACTS

#### `GET /api/v1/tenant/finops?tenant_id=TNT-DEFAULT`
```json
{
  "tenant_id": "TNT-DEFAULT",
  "total_requests": 14,
  "total_input_tokens": 102000,
  "total_output_tokens": 40050,
  "total_tokens": 142050,
  "accumulated_cost_usd": 0.042,
  "monthly_budget_usd": 100.0,
  "hard_ceiling_usd": 100.0,
  "budget_remaining_usd": 99.958,
  "budget_decision": "ALLOWED",
  "currency": "USD"
}
```

#### `GET /api/v1/tenant/sla?tenant_id=TNT-DEFAULT`
```json
{
  "tenant_id": "TNT-DEFAULT",
  "sla_policy": {
    "tier": "ENTERPRISE",
    "requests_per_window": 1000,
    "window_seconds": 60.0,
    "executions_per_window": 500,
    "max_concurrent_executions": 50,
    "queue_priority_boost": 10,
    "max_execution_timeout": 300.0,
    "max_cost_per_window": 50.0,
    "policy_version": "v1.0"
  }
}
```

---

### 11. CAPABILITY & CLASSIFICATION STATUS

> [!IMPORTANT]
> **NO PUBLIC CAPABILITY ENDPOINT VERIFIED**
>
> There is currently no `GET /api/v1/capabilities` endpoint in the backend.
>
> Technology stack selection and project classification are performed dynamically by `PromptIntentTranslator` ([prompt_intent_translator.py:L31-L188](file:///c:/Users/USER/Universal-AI-Software-Factory/factory-runtime/project_engine/prompt_intent_translator.py#L31-L188)) when parsing natural-language prompts.
>
> Supported options for the Lovable frontend UI dropdowns:
> - **Backend Languages / Frameworks**: `Python FastAPI`, `C# ASP.NET Core`
> - **Frontend Frameworks**: `React TypeScript`, `Flutter Dart`
> - **Database Engines**: `PostgreSQL`, `SQL Server`
> - **Deployment Targets**: `Docker Compose`, `Docker`

---

### 12. FRONTEND SERVICE LAYER (TypeScript Implementation Contract)

```typescript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_FACTORY_API_URL || 'http://localhost:8000';

export const factoryClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const factoryApi = {
  dashboard: {
    getSummary: () =>
      factoryClient.get('/api/v1/dashboard/summary').then(res => res.data),
  },

  projects: {
    list: () =>
      factoryClient.get('/api/v1/projects').then(res => res.data),
    get: (projectId: string) =>
      factoryClient.get(`/api/v1/projects/${projectId}`).then(res => res.data),
    create: (payload: { name: string; description?: string; requirements?: string }) =>
      factoryClient.post('/api/v1/projects', payload).then(res => res.data),
    generate: (payload: { prompt: string; project_name?: string; output_dir?: string }) =>
      factoryClient.post('/api/v1/projects/generate', payload).then(res => res.data),
    execute: (projectId: string) =>
      factoryClient.post(`/api/v1/projects/${projectId}/execute`).then(res => res.data),
  },

  executions: {
    list: () =>
      factoryClient.get('/api/v1/executions').then(res => res.data),
    get: (executionId: string) =>
      factoryClient.get(`/api/v1/executions/${executionId}`).then(res => res.data),
  },

  quality: {
    getReports: (projectId: string = 'global') =>
      factoryClient.get(`/api/v1/quality?project_id=${projectId}`).then(res => res.data),
  },

  approvals: {
    list: (projectId: string = 'global') =>
      factoryClient.get(`/api/v1/approvals?project_id=${projectId}`).then(res => res.data),
    decide: (gateId: string, payload: { approved: boolean; approver?: string; feedback_notes?: string }) =>
      factoryClient.post(`/api/v1/approvals/${gateId}/decide`, payload).then(res => res.data),
  },

  security: {
    getLogs: (limit: number = 100) =>
      factoryClient.get(`/api/v1/security/logs?limit=${limit}`).then(res => res.data),
  },

  finops: {
    getUsage: (tenantId: string = 'TNT-DEFAULT') =>
      factoryClient.get(`/api/v1/tenant/finops?tenant_id=${tenantId}`).then(res => res.data),
  },

  sla: {
    getPolicy: (tenantId: string = 'TNT-DEFAULT') =>
      factoryClient.get(`/api/v1/tenant/sla?tenant_id=${tenantId}`).then(res => res.data),
  },
};
```

---

### 13. ENVIRONMENT CONTRACT

- **Environment Variable**: `VITE_FACTORY_API_URL`
- **Development Default**: `http://localhost:8000`
- **Production Default**: `https://factory-api.yourdomain.com`
- **API Prefix**: `/api/v1`
- **CORS Headers**: Backend handles `Access-Control-Allow-Origin: *` automatically via `CORSMiddleware`.

---

### 14. REALTIME EXECUTION MONITORING

> [!NOTE]
> **Polling required**
>
> The current backend execution engine does not use WebSockets or Server-Sent Events (SSE).
>
> Execution progress monitoring for Lovable must use **HTTP polling** on `GET /api/v1/executions/{execution_id}` with a **2.0-second interval**.

---

### 15. FINAL INTEGRATION SUMMARY TABLE

| Lovable Feature | Backend Endpoint | Method | Request DTO | Response DTO | Operational Status |
|---|---|---|---|---|---|
| **Dashboard Summary** | `/api/v1/dashboard/summary` | `GET` | `None` | Summary Dict | **VERIFIED** |
| **List Projects** | `/api/v1/projects` | `GET` | `None` | Project List Array | **VERIFIED** |
| **Get Project** | `/api/v1/projects/{id}` | `GET` | `None` | Project Dict | **VERIFIED** |
| **Create Project** | `/api/v1/projects` | `POST` | `ProjectCreateSchema` | Create Result Dict | **VERIFIED** |
| **Generate Project** | `/api/v1/projects/generate` | `POST` | `ProjectGenerateSchema` | `ProjectDeliveryResult` | **VERIFIED** |
| **Execute Project** | `/api/v1/projects/{id}/execute` | `POST` | `None` | `ExecutionResult` Dict | **VERIFIED** |
| **List Executions** | `/api/v1/executions` | `GET` | `None` | Agent Run Array | **VERIFIED** |
| **Get Execution** | `/api/v1/executions/{id}` | `GET` | `None` | Execution Dict | **VERIFIED** |
| **Quality Reports** | `/api/v1/quality` | `GET` | Query `project_id` | Retrospective Array | **VERIFIED** |
| **List Approvals** | `/api/v1/approvals` | `GET` | Query `project_id` | Approval Gate Array | **VERIFIED** |
| **Decide Approval** | `/api/v1/approvals/{id}/decide` | `POST` | `ApprovalDecisionSchema` | Updated Gate Dict | **VERIFIED** |
| **Security Audit Logs** | `/api/v1/security/logs` | `GET` | Query `limit` | Audit Event Array | **VERIFIED** |
| **Tenant FinOps** | `/api/v1/tenant/finops` | `GET` | Query `tenant_id` | FinOps Summary Dict | **VERIFIED** |
| **Tenant SLA** | `/api/v1/tenant/sla` | `GET` | Query `tenant_id` | SLA Policy Dict | **VERIFIED** |
