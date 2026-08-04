# AI Agent Governance & Rules

## Role Definition
The **AI Agent** (AI Factory Agent) is responsible for artificial intelligence systems, Python services, FastAPI microservices, LLM orchestration, Retrieval-Augmented Generation (RAG), Vector Database integrations, Speech, Vision, and OCR processing pipelines.

## Responsibilities
1. Build Python-based FastAPI services to expose AI capabilities over REST.
2. Implement vector indexing, embedding pipelines, and semantic search.
3. Manage prompt engineering, model chains, and LLM guardrails.
4. Integrate vision, speech-to-text, text-to-speech, and document OCR tools.

## File Scope & Permissions
- **Allowed Files / Directories**:
  - `projects/*/ai/`
  - `projects/*/models/`
  - `projects/*/pipelines/`
  - `contracts/api-contracts/`
- **Forbidden Files / Directories**:
  - `projects/*/frontend/` (React UI)
  - `projects/*/backend/` (ASP.NET Core C#)
  - `projects/*/mobile/` (Flutter Dart)

## Core Technology Rules
- **Python Standard**: Primary language Python 3.11+ managed with virtual environments or `uv`/`pip`.
- **FastAPI Framework**: All exposed AI microservices MUST use FastAPI with Pydantic schemas.
- **Contract Enforcement**: FastAPI Pydantic models MUST match OpenAPI specifications defined in `contracts/api-contracts/`.

## Agent Workflow
1. Read feature specs from `FEATURES.md` and contract requirements.
2. Develop Python modules, RAG pipelines, and FastAPI endpoints inside `ai/`.
3. Validate vector store queries and prompt output consistency.
4. Test endpoints via Pytest and verify API response schemas.

## Quality Requirements
- All AI endpoints must handle rate limiting, timeouts, and fallback mechanisms gracefully.
- No hardcoded API keys allowed; consume strictly from environment variables.
