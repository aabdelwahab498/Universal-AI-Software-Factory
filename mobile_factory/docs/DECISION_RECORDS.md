# Master Architecture Decision Records (ADRs)

```
Document Version: 1.0.0
Engine: Autonomous AI Software Architect Engine
Stage: Stage 10 — Autonomous Software Architecture Intelligence
```

---

## Index of Standard ADRs

### ADR-001: Adoption of Clean Architecture + DDD for Core Systems
- **Status**: ACCEPTED
- **Context**: The Universal AI Software Factory requires maintainable, testable, and framework-decoupled core business domain models.
- **Decision**: Adopt Clean Architecture and Domain-Driven Design (DDD) as the standard architectural baseline.
- **Consequences**: Decouples business rules from UI and external infrastructure, allowing downstream code generation to produce clean, modular layers.

---

### ADR-002: Selection of Flutter (Dart 3.x) for Cross-Platform Mobile
- **Status**: ACCEPTED
- **Context**: Cross-platform mobile client generation requires high native performance, declarative UI, and unified iOS/Android codebases.
- **Decision**: Select Flutter with Dart 3.x and BLoC/Cubit state management.
- **Consequences**: Single codebase targets iOS, Android, Desktop, and Web with native execution speed.

---

### ADR-003: Selection of ASP.NET Core (net8.0 C#) for Backend APIs
- **Status**: ACCEPTED
- **Context**: High-performance backend API execution requires strong typing, async/await runtime, and native dependency injection.
- **Decision**: Select ASP.NET Core Clean Architecture for primary backend services.
- **Consequences**: Provides sub-millisecond API routing, Entity Framework Core ORM integration, and OpenAPI Swagger documentation.

---

### ADR-004: Selection of Python FastAPI for AI Agent Services
- **Status**: ACCEPTED
- **Context**: AI agent integration, LLM prompt execution, and async background tasks require Python ecosystem support.
- **Decision**: Select Python FastAPI with Pydantic v2 schemas for dedicated AI services.
- **Consequences**: Provides seamless Python LLM library integration while maintaining async REST API endpoints.

---

### ADR-005: Selection of PostgreSQL 15+ for Relational Data Storage
- **Status**: ACCEPTED
- **Context**: Data integrity, complex queries, JSONB document storage, and ACID transactions require an enterprise-grade relational database.
- **Decision**: Select PostgreSQL 15+ as primary relational database engine.
- **Consequences**: Provides 3NF relational normalization, B-Tree indexes, foreign key constraints, and Flyway/EF Core versioned migrations.
