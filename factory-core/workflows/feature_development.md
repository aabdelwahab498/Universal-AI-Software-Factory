# Workflow: Feature Development

Standard lifecycle for implementing new product capabilities:

## 1. Specification & Contract Setup
- Product requirement added to `FEATURES.md`.
- Architect Agent defines or updates OpenAPI contract DTOs in `contracts/api-contracts/`.

## 2. Factory Delegation
- **Backend Agent**: Implements domain logic, EF Core database models, and API controller endpoints.
- **AI Agent**: Implements microservice logic, prompt chains, or vector indexing if required.
- **Frontend / Mobile Agent**: Implements UI components and connects API services to match contracts.
- **Flutter Rapid Preview**: Mobile Agent validates mobile UI via `flutter run -d chrome`.

## 3. Local Verification
- Developers run linting, unit tests, and local build commands (`dotnet test`, `npm test`, `pytest`, `flutter test`).

## 4. Quality Gate Submission
- QA Agent verifies test coverage, static analysis, and contract schema compliance.
- Security Agent performs secret scan and authorization check.

## 5. Merging & Documentation Sync
- Code merged to target branch.
- Update `CHANGELOG.md`, `API_MAP.md`, and `SESSION_HISTORY.md`.
