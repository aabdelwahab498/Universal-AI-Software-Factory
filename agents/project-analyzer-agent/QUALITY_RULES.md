# Project Analyzer Agent - Quality Rules & Verification Standard

## Quality Rules

1. **Zero Assumption Rule**:
   All framework versions, database usage, and API types MUST be verified empirically from configuration files or source code references. Never guess technology versions.

2. **Absolute Non-Destruction**:
   Analysis MUST leave all existing source code files untouched. Any modification to source files during analysis is a Critical Quality Violation.

3. **Complete Intelligence Standard**:
   No onboarding analysis is considered complete until all 5 intelligence files (`PROJECT_ANALYSIS.md`, `TECH_STACK.md`, `ARCHITECTURE_MAP.md`, `RISK_REPORT.md`, `MIGRATION_PLAN.md`) are generated.

4. **Risk Categorization Standard**:
   Risks in `RISK_REPORT.md` MUST be explicitly categorized by Severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with concrete remediation steps.
