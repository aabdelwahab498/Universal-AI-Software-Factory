# Git Workflow Specification

## Branching Strategy

```
  main (Production Releases / v0.1.0)
   ▲
   │  Release Tagging & Merge
  staging (Pre-release Verification)
   ▲
   ├── feature/<short-name>  (New features/agents/commands)
   └── fix/<short-name>      (Bug fixes)
```

- **`main`**: Production-ready, tagged releases (`v0.1.0`, `v0.2.0`). Protected branch.
- **`staging`**: Integration branch for pre-release validation.
- **`feature/*`**: Short-lived feature branches for adding agents, commands, or infrastructure specs.
- **`fix/*`**: Bug fix branches.

## Conventional Commit Standards
All commits MUST adhere to Conventional Commits:
- `feat(agent): add factory-quality-inspector-agent`
- `feat(commands): implement continue-session command`
- `docs(standards): add enterprise-stack-policy.md`
- `fix(gateway): resolve Nginx proxy pass route header`
- `chore(release): prepare v0.1.0 release files`

## Release Tagging Procedure
1. Bump version in `VERSION` file.
2. Finalize changes in `CHANGELOG.md`.
3. Merge `staging` to `main`.
4. Tag commit: `git tag -a v0.1.0 -m "Release v0.1.0"`.
