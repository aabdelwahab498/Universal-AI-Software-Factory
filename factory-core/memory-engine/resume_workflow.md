# Session Memory Engine - Resume Workflow Spec

## Purpose
The **Resume Workflow** defines the protocol for restoring state from past sessions, reading historical decisions, analyzing unresolved backlog items, and generating a `SESSION_RESUME_REPORT.md` so engineering work can continue with zero context loss.

```
[Target Project Identified]
           │
           ▼
[Step 1: Execute context_loader.md]
           │
           ▼
[Step 2: Read Last Session Entry in SESSION_HISTORY.md]
           │
           ▼
[Step 3: Audit ADR Constraints in DECISIONS.md]
           │
           ▼
[Step 4: Parse Unreleased Items in CHANGELOG.md]
           │
           ▼
[Step 5: Extract Priority 1 Items from TODO.md]
           │
           ▼
[Step 6: Generate SESSION_RESUME_REPORT.md]
```

## Session Restoration Checklist
- [x] Read last session summary and list of modified files.
- [x] Verify state of git repository (clean working tree vs. pending changes).
- [x] Confirm no uncontracted API changes exist.
- [x] Output `SESSION_RESUME_REPORT.md` with high-priority next actions.
