# Git Knowledge Management & Commit Standards

## Knowledge Maintenance Rules
1. **Synchronized Documentation**: Every major pull request or code change MUST update corresponding documentation (`CHANGELOG.md`, `ARCHITECTURE.md`, `SESSION_HISTORY.md`).
2. **Session Persistence**: Development sessions must record accomplishments, files changed, and next steps in `SESSION_HISTORY.md`.

## Commit Message Conventions
Commits must follow Conventional Commits standard:
- `feat(frontend): add user login page`
- `feat(backend): implement auth controller and JWT issuance`
- `feat(ai): add fastAPI RAG query endpoint`
- `fix(mobile): resolve layout clipping on tablet screens`
- `docs(architecture): update API_MAP.md for v1 endpoints`
- `chore(deps): update dotnet package references`

## Branching Strategy
- `main` / `master`: Production-ready code.
- `staging`: Pre-release testing environment.
- `feature/<ticket-id>-<short-description>`: Feature development branch.
- `fix/<ticket-id>-<short-description>`: Bug fix branch.
