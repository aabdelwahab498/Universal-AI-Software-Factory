# Workflow: Code Review

Criteria and execution flow for peer and agent code reviews:

## Review Checkpoints

1. **Architectural Compliance**:
   - Does code respect factory boundaries?
   - Is business logic isolated from UI components?
   - Are API endpoints contract-driven?

2. **Code Quality & Maintainability**:
   - Are variables and methods named cleanly according to standards?
   - Is logic free of redundant calculations or complex anti-patterns?
   - Are async/await calls non-blocking?

3. **Test & Coverage Checklist**:
   - Do new features include unit/integration tests?
   - Does test coverage meet or exceed factory threshold (80%)?

4. **Documentation Sync**:
   - Have `CHANGELOG.md` and `SESSION_HISTORY.md` been updated?
