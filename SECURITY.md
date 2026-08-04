# Security Policy

## 1. Reporting a Vulnerability

If you discover a security vulnerability within the Universal AI Software Factory:
- **Do NOT create a public GitHub issue.**
- Email details to `security@factory.internal` or contact the Security Lead directly.
- Include a summary of the issue, reproduction steps, and potential impact.

---

## 2. Secret Management Rules

- **Zero Hardcoded Secrets**: API keys, passwords, database credentials, or private keys MUST NEVER be committed to source control.
- All secrets must be passed strictly via environment variables defined in `ENVIRONMENT.md`.
- Automated secret scanning is enforced on every commit via `.github/workflows/security-validation.yml`.

---

## 3. Environment Variable Policy

- Secret variables must be loaded from local `.env` files that are ignored by `.gitignore`.
- Production credentials must be injected dynamically via Key Vaults or secure environment managers.

---

## 4. Dependency Security Rules

- All dependencies in `package.json`, `.csproj`, `requirements.txt`, and `pubspec.yaml` must undergo vulnerability scanning.
- Dependencies with critical or high severity vulnerabilities MUST be patched or replaced before release tagging.
