# Universal AI Software Factory Architecture

## Executive Overview
The Universal AI Software Factory is an enterprise-grade, reusable AI-powered software engineering environment designed to import, analyze, document, develop, test, deploy, and maintain software projects across web, mobile, backend, AI, SaaS, and enterprise domains.

## 11 Specialized Factory Agents

```
┌─────────────────────────────────────────────────────────────┐
│             factory-quality-inspector-agent                 │
│  (Meta-governance auditor for factory structure & health)   │
└──────────────────────────┬──────────────────────────────────┘
                           │ Continuous Health Auditing
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 Management & Analysis Layer                 │
│  - architect-agent                                          │
│  - project-analyzer-agent                                   │
│  - factory-orchestrator-agent                               │
└──────────────────────────┬──────────────────────────────────┘
                           │ Execution Delegation
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 Specialized Production Agents               │
│  - frontend-agent (React/TS/Lovable UI)                     │
│  - backend-agent (ASP.NET Core/C#/EF Core)                  │
│  - ai-agent (Python/FastAPI/RAG/Vector DB)                  │
│  - flutter-agent (Mobile / flutter run -d chrome)           │
│  - database-agent (SQL/Migrations/Indexes)                  │
│  - security-agent (Auth/Secrets/OWASP)                      │
│  - qa-agent (Tests/Quality Gates)                           │
└─────────────────────────────────────────────────────────────┘
```

1. **Architect Agent** (`architect-agent/`)
2. **Project Analyzer Agent** (`project-analyzer-agent/`)
3. **Factory Orchestrator Agent** (`factory-orchestrator-agent/`)
4. **Factory Quality Inspector Agent** (`factory-quality-inspector-agent/`)
5. **Frontend Agent** (`frontend-agent/`)
6. **Backend Agent** (`backend-agent/`)
7. **AI Agent** (`ai-agent/`)
8. **Flutter Agent** (`flutter-agent/`)
9. **Database Agent** (`database-agent/`)
10. **Security Agent** (`security-agent/`)
11. **QA Agent** (`qa-agent/`)
