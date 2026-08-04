# Project Analyzer Agent - Responsibilities

## 1. Project Type & Technology Detection
Automatically scan codebase manifests to identify project technologies:
- **Web Frontend**: React (`package.json`), Angular (`angular.json`), Vue (`vue.config.js`), Lovable UI setups.
- **Mobile**: Flutter (`pubspec.yaml`), React Native, iOS (Swift), Android (Kotlin/Gradle).
- **Backend**: ASP.NET Core (`.csproj`), Node.js (`express`/`nest`), Python (`FastAPI`/`Django`/`Flask`), Java (Spring), Go.
- **AI & Data Systems**: Python LLM pipelines (`LangChain`/`LlamaIndex`), PyTorch, TensorFlow, Vector DBs (Chroma/PgVector/Qdrant).

## 2. Deep Structural & Architectural Analysis
Inspect and document:
- **Folder Topology**: Monorepo vs. Microservices vs. Monolith layout.
- **Dependencies**: Outdated, vulnerable, or conflicting library packages.
- **Framework Versions**: Explicit version numbers across runtimes.
- **Architecture Style**: Layered / Clean Architecture vs. MVC vs. Micro-frontends.
- **Database Usage**: ORMs (Entity Framework Core, Prisma, SQLAlchemy) and raw drivers.
- **API Communication**: REST, GraphQL, gRPC, WebSocket endpoints.
- **Authentication**: JWT, OAuth2, Session cookies, Identity providers.
- **Deployment Method**: Docker, Kubernetes, Nginx, Serverless, Cloud VPS.

## 3. Intelligence File Generation
Synthesize analysis into 5 core documents inside `projects/<project-name>/`:
- `PROJECT_ANALYSIS.md`: Overall structural overview and organizational audit.
- `TECH_STACK.md`: Complete dependency and version inventory.
- `ARCHITECTURE_MAP.md`: Topology diagram, API map, and DB flow.
- `RISK_REPORT.md`: Security flaws, technical debt, and architectural risks.
- `MIGRATION_PLAN.md`: Step-by-step roadmap to adapt project to factory standards.

## 4. Agent Assignment & Workflow Orchestration
Assign specialized factory agents based on analysis findings:
- Assign `frontend-agent` for React/Angular/Vue/Lovable UI.
- Assign `backend-agent` for ASP.NET Core/Node.js backend services.
- Assign `ai-agent` for Python/FastAPI/RAG pipelines.
- Assign `flutter-agent` for Flutter/Dart mobile apps.
- Assign `database-agent` for SQL/NoSQL schema migrations.
- Assign `security-agent` & `qa-agent` for security audit & quality gate setup.
