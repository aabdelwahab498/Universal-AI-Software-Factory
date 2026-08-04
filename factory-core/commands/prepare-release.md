# Command: Prepare Release

## Purpose
Verify quality gate compliance, bump semantic version numbers, finalize changelogs, and build production artifacts for a release candidate.

## Required Agents
- `qa-agent` (Quality Verification)
- `security-agent` (Security Sign-off)
- `factory-orchestrator-agent` (Release Coordination)

## Input
- Target release version (`vX.Y.Z`).

## Workflow Steps
1. Execute full test suite across all factories (`dotnet test`, `pytest`, `flutter test`, `npm test`).
2. Run `security-audit` command and confirm clearance.
3. Update version strings across `.csproj`, `package.json`, `pubspec.yaml`, `pyproject.toml`.
4. Finalize release notes in `CHANGELOG.md` under `[vX.Y.Z]`.
5. Create release git tag `vX.Y.Z`.

## Output
- Tagged release candidate and finalized `CHANGELOG.md`.

## Quality Checks
- 100% test pass rate across all factories.
- Formal sign-off from QA and Security agents.
