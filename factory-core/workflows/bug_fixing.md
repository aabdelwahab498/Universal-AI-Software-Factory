# Workflow: Bug Fixing

Protocol for diagnosing, patching, and verifying defect resolution:

## 1. Issue Triage & Reproduction
- Capture error logs, stack traces, and reproduction steps.
- Create automated failing test reproducing the bug.

## 2. Root Cause Analysis (RCA)
- Inspect authoritative code sources and log output. Never guess logic or mask symptoms.
- Record findings in `SESSION_HISTORY.md`.

## 3. Targeted Fix
- Implement minimal required code change to fix underlying defect without breaking API contracts.

## 4. Verification & Regression Check
- Run failing test to confirm resolution.
- Execute full test suite to guarantee zero regression.

## 5. Documentation & Changelog Update
- Log fix details under `[Fixed]` in `CHANGELOG.md`.
