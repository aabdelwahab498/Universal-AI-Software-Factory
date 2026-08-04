# Workflow: Security Review

Mandatory security auditing prior to release tagging:

## 1. Static Security Analysis (SAST)
- Scan repository for exposed credentials, private keys, or API tokens.
- Verify zero hardcoded secrets in `ENVIRONMENT.md` or source code.

## 2. Dependency Vulnerability Scan
- Run vulnerability audits across package managers:
  - `dotnet list package --vulnerable`
  - `npm audit`
  - `pip audit` / `safety check`

## 3. OWASP Top 10 Audit
- **Authentication**: JWT signature verification, expiration checks, refresh token rotation.
- **Authorization**: Role-Based Access Control (RBAC) enforced on protected endpoints.
- **Injection**: Parameterized SQL queries via EF Core / ORM.
- **XSS & CORS**: Input sanitization, strict Content Security Policy (CSP), CORS origin restrictions.

## 4. Clearance
- Security Agent issues formal approval in release notes.
