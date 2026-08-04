# Universal Architectural Standards

## Core Principles

### 1. Decoupled Production Factories
The factory consists of 5 independent production units:
1. **Frontend Factory** (UI & Client State)
2. **Backend Factory** (Domain Logic & Relational Data)
3. **AI Factory** (Intelligence, Models & RAG)
4. **Mobile Factory** (Cross-Platform Mobile Apps)
5. **Infrastructure Factory** (Containerization & Deployment)

No factory is allowed to break another factory. All cross-boundary interactions occur strictly via API Contracts (`contracts/api-contracts/`).

### 2. Contract-Driven Development (CDD)
Before implementing any feature that spans multiple components:
1. Architect Agent updates or creates the OpenAPI spec in `contracts/api-contracts/`.
2. Frontend, Backend, AI, and Mobile agents generate client/server stubs from the contract.
3. Automated integration tests verify contract adherence.

### 3. Stateless Application Tier
All application tier services (ASP.NET Core, FastAPI) must remain stateless. Session state and tokens are managed via JWT or Redis to allow horizontal scaling.
