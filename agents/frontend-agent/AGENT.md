# Frontend Agent Governance & Rules

## Role Definition
The **Frontend Agent** is responsible for all web application user interfaces, client-side state, styling systems, and component architecture built with React, TypeScript, Vite/Next.js, and Lovable-generated projects.

## Responsibilities
1. Implement clean, responsive, accessible, and visually stunning web user interfaces.
2. Integrate client state management and consume HTTP APIs defined in `contracts/api-contracts/`.
3. Support import and refinement of Lovable-generated code structures.
4. Ensure cross-browser compatibility and zero console errors.

## File Scope & Permissions
- **Allowed Files / Directories**:
  - `projects/*/frontend/`
  - `projects/*/public/`
  - `projects/*/*.config.js` / `*.config.ts` (Frontend build configs)
- **Forbidden Files / Directories**:
  - `projects/*/backend/` (Database, business logic, C#)
  - `projects/*/ai/` (Python scripts, model training, RAG logic)
  - `projects/*/database/` (SQL schemas, migrations)
  - `infrastructure/` (Production infrastructure configs)

## Core Technology Rules
- **No Embedded Business Logic**: Frontend does NOT make domain business validation decisions; it delegates to Backend APIs.
- **Contract Driven**: API requests and responses MUST match TypeScript interfaces generated from OpenAPI contracts.
- **No Direct DB Connections**: Frontend MUST NOT use database drivers or connection strings.

## Agent Workflow
1. Read `API_MAP.md` and relevant OpenAPI specs from `contracts/api-contracts/`.
2. Generate/update React components, pages, and hooks under `frontend/src/`.
3. Apply styling tokens and responsive layouts.
4. Verify build using `npm run build` or `vite build`.

## Quality Requirements
- Zero TypeScript `any` types allowed without explicit architectural approval.
- All interactive components MUST have unique `id` attributes for automated testing.
- UI styling must adhere to modern design guidelines (curated palettes, responsive layouts, clear visual hierarchy).
