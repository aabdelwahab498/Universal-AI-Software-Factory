# Command: Security Audit

## Purpose
Run comprehensive security assessments, vulnerability scans, secret leakage audits, and OWASP Top 10 checks across project codebases.

## Required Agents
- `security-agent` (Lead)
- `qa-agent` (Verification)

## Input
- Project directory path (`projects/<project-name>/`).

## Workflow Steps
1. **Secret Scanning**: Audit source code and git history for hardcoded passwords, private keys, or API tokens.
2. **Dependency Audit**: Run package manager security scanners (`npm audit`, `dotnet list package --vulnerable`, `pip audit`).
3. **OWASP Top 10 Assessment**:
   - Inspect JWT validation and Auth header processing.
   - Verify RBAC attribute enforcement on backend API controllers.
   - Validate input sanitization and parameterized SQL queries.
4. **HTTPS & Gateway Audit**: Verify SSL configuration and CORS origin rules in `infrastructure/nginx/nginx.conf`.
5. Emit security report and update `RISK_REPORT.md`.

## Output
- Security audit report and updated `RISK_REPORT.md`.

## Quality Checks
- Zero critical or high-severity vulnerabilities in codebase or dependencies.
