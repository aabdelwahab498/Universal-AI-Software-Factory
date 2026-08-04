# Workflow: Release Process

Step-by-step procedures for cutting production software releases:

## 1. Release Candidate (RC) Preparation
- Create release branch `release/vX.Y.Z`.
- Freeze non-critical feature additions.

## 2. Final Quality & Security Audit
- QA Agent runs full automated test matrix.
- Security Agent performs `security_review.md`.

## 3. Version Bumping & Changelog Finalization
- Update Semantic Version (`vX.Y.Z`) across `package.json`, `.csproj`, `pubspec.yaml`, and `pyproject.toml`.
- Move `[Unreleased]` items into `[vX.Y.Z]` release section in `CHANGELOG.md`.

## 4. Git Tagging & Release Asset Build
- Merge release branch to `main`.
- Tag commit with git tag `vX.Y.Z`.
- Build container images and release artifacts.
