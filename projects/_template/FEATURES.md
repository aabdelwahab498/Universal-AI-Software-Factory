# Product Features & Roadmap

## Feature Matrix

| ID | Feature Name | Description | Owning Factory | Status | Target Milestone |
|---|---|---|---|---|---|
| FEAT-001 | User Authentication | Login, Register, JWT handling | Backend & Frontend | Planned | v1.0.0 |
| FEAT-002 | AI Assistant RAG | Vector search & document QA | AI Factory | Planned | v1.0.0 |
| FEAT-003 | Mobile Dashboard | Key metrics & mobile UI | Mobile Factory | Planned | v1.1.0 |

---

## Detailed Specifications

### FEAT-001: User Authentication
- **User Story**: As a user, I can log in using email/password so that I can access protected endpoints.
- **Acceptance Criteria**:
  - [ ] JWT issued upon successful authentication.
  - [ ] Refresh token flow supported.
  - [ ] Password salted and hashed with Argon2 or BCrypt.
- **Dependencies**: Backend ASP.NET Core Identity, PostgreSQL.
