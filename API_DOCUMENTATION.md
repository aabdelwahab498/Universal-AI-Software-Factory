# API Documentation (v0.20.4 REST Control Server)

## Base URL
`http://localhost:8000`

## Endpoints Summary

### 1. `POST /projects`
Registers a new software project.

* **Request Payload**:
```json
{
  "name": "Mishkat Platform",
  "vision": "AI Quran learning and voice analytics platform",
  "domain": "EdTech Products"
}
```

* **Response (201 Created)**:
```json
{
  "project_id": "proj-a1b2c3d4",
  "name": "Mishkat Platform",
  "vision": "AI Quran learning and voice analytics platform",
  "domain": "EdTech Products",
  "status": "CREATED",
  "created_at": 1785984000.0
}
```

---

### 2. `POST /projects/{project_id}/execute`
Triggers job execution across registered agent workers.

* **Response (200 OK)**:
```json
{
  "execution_id": "exec-9f8e7d6c",
  "project_id": "proj-a1b2c3d4",
  "status": "COMPLETED",
  "started_at": 1785984005.0,
  "logs": [
    "Execution 'exec-9f8e7d6c' initialized for project 'Mishkat Platform'.",
    "Invoking ArchitectAgent (Attempt 1)...",
    "ArchitectAgent completed in 0.02s.",
    "Execution finished with status 'COMPLETED'."
  ],
  "error_message": null
}
```

---

### 3. `GET /projects/{project_id}/status`
Query current project state.

---

### 4. `GET /executions/{execution_id}`
Query execution details and logs.

---

### 5. `GET /agents`
List registered executable agent workers.

---

### 6. `GET /health`
System status and diagnostics.
