# Control Plane Freeze Review

**Component:** `factory-runtime/api/` (FastAPI control plane) and `factory-console/` (React SPA administration console)

---

## 1. Architecture Review

| Aspect | Observation |
|--------|--------------|
| **Separation** | The control‑plane lives under `factory-runtime/api/` and only imports runtime services (`execution_engine`, `persistent_memory`, `agent_roles`, etc.). It does **not** import any UI code; the UI is a completely independent `factory‑console/` SPA that talks to the API over HTTP. This respects a clean front‑end / back‑end boundary.
| **Frontend Dependency** | No frontend libraries (React, TypeScript) are referenced from the backend. The only backend dependency on the UI is the hard‑coded base URL `http://localhost:8000` used by `factory‑console/src/api.ts`. This is a **runtime** configuration, not a code‑level coupling, and therefore does not pollute the core engine.
| **Business Rules** | All core business logic (project creation, execution orchestration, approval gating, memory persistence, quality governance, security hardening) remains in the engine packages (`factory-runtime/...`). The API layer merely forwards requests, records minimal metadata, and returns DTOs. The UI contains only presentation logic and user interaction handling.
| **API Cleanliness** | The endpoints are grouped by domain (`/dashboard`, `/projects`, `/executions`, `/agents`, `/approvals`, `/memory`, `/quality`, `/security`, `/admin`). They expose thin CRUD‑style operations and reuse the DTOs defined in `api/schemas.py`. Backward‑compatibility aliases (`CreateProjectRequest`, `ProjectResponse`, etc.) have been added to avoid breaking existing callers.
| **Intended Audience** | The console is designed as an *internal* administration tool for operators, founders, and DevOps staff. No public‑facing authentication/authorization layer has been added yet, but the architecture allows such a layer to be introduced without impacting the core engine.

---

## 2. Separation Assessment

> **[IMPORTANT]** The control plane is **properly isolated** from the core factory engine:
> - It resides in its own package (`factory‑runtime/api`).
> - It imports only service interfaces; it does **not** import UI code.
> - UI code (`factory‑console`) lives in a separate directory and communicates exclusively via HTTP.

Potential coupling points:
- Direct imports of concrete engine implementations (`FactoryExecutionEngine`, `PersistentIntelligenceMemory`, etc.) rather than abstract interfaces. This makes the API layer tightly coupled to the current implementation but still kept within the backend boundary.
- Hard‑coded URLs in the SPA (`API_BASE = "http://localhost:8000/api/v1"`). This is a configuration concern, not a structural dependency.

---

## 3. Freeze Recommendation

### Files to be **frozen** (no further changes without a formal change request)
- **Backend API**
  - `factory-runtime/api/app.py`
  - `factory-runtime/api/schemas.py`
- **Frontend Console** (treated as an internal admin UI)
  - `factory-console/package.json`
  - `factory-console/public/index.html`
  - All files under `factory-console/src/` (components, `api.ts`, `App.tsx`, `index.tsx`)
- **Version bump**
  - `VERSION`

These files should be version‑controlled and only modified through a dedicated release process because they constitute the stable management interface for the factory.

### Recommended Freeze Process
1. Tag the repository at `v0.21.0`.
2. Add a `README.md` entry stating that the control‑plane is **frozen** for the current release.
3. Enable a CI gate that blocks direct commits to the above paths unless a `freeze‑override` label is present on the PR.
4. Document the approved change‑request workflow for any future API extension (e.g., adding authentication).

---

## 4. Remaining Risks & Technical Debt

> **[WARNING]** The following items represent technical debt that should be tracked for the next iteration:
- **Authentication & Authorization** – Currently no RBAC is enforced on the API. All endpoints are open‑access, which is unsuitable for production environments.
- **Hard‑coded UI configuration** – `API_BASE` is fixed to `localhost`. Deployment scripts must replace this value for non‑local environments.
- **Static Sample Data** – `SecurityView` and `QualityView` contain hard‑coded placeholder records. Real data pipelines need to feed these views.
- **Limited Error Handling** – API endpoints raise generic `HTTPException` only for missing resources; finer‑grained validation and detailed error codes are absent.
- **Coupling to Concrete Implementations** – The API imports concrete engine classes instead of abstract interfaces, making future refactoring slightly more painful.
- **Missing Endpoints** – Some legacy imports (e.g., `get_project_status`) still exist in `factory-runtime/api/__init__.py`. They are not currently provided, which caused unit‑test import failures. A cleanup of stale re‑exports is advisable.
- **Testing Coverage Gaps** – The new control‑plane endpoints have basic tests, but edge‑case scenarios (pagination, large payloads, concurrency) are not covered.
- **Styling / Theming** – UI components use inline CSS; a design system would improve maintainability and accessibility.

---

## 5. Conclusion

The **Factory Control Plane** is cleanly separated from the backend engine and does not introduce frontend dependencies into core runtime code. All business rules remain inside the backend services, and the API surface is reusable and version‑stable. By freezing the identified files and addressing the listed technical debt (especially authentication), the component can serve as a reliable internal administration console for the AI Software Factory.

---

*Prepared by the Chief Software Architect – Freeze Review*
