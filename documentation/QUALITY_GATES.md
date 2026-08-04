# Universal Factory Quality Gates

Before accepting or merging any pull request or feature addition, all code changes MUST pass through the following 4 Quality Gates:

## Gate 1: Code Analysis & Static Checks
- **Frontend / Mobile**: ESLint, Prettier, TypeScript strict compilation, Dart analyzer (`flutter analyze`).
- **Backend**: `dotnet format`, C# compiler zero warnings policy for domain models.
- **AI Service**: Ruff, Flake8, Python static type checking (`mypy`).

## Gate 2: Automated Unit & Integration Testing
- Backend unit test coverage >80% (`dotnet test`).
- AI service endpoint verification (`pytest`).
- Flutter widget tests (`flutter test`).

## Gate 3: Security & Secret Auditing
- Secret scan verification (zero API keys or passwords in commit diffs).
- Dependency vulnerability check (`npm audit`, `dotnet list package --vulnerable`, `pip audit`).
- RBAC and JWT token signature verification check.

## Gate 4: Documentation Synchronization
- Mandatory updates to `CHANGELOG.md`, `SESSION_HISTORY.md`, `API_MAP.md`, or `ARCHITECTURE.md`.
