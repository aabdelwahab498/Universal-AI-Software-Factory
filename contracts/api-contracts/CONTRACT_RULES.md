# API Contract Governance & Rules

## Contract System Principles

1. **Single Source of Truth**:
   All communication between Frontend, Mobile, Backend, and AI microservices MUST be defined using OpenAPI 3.0+ specifications stored under `contracts/api-contracts/`.

2. **DTO Strictness**:
   - Every request body MUST define a strict schema with required fields.
   - Every response status code (200, 400, 401, 403, 404, 500) MUST specify explicit DTO schemas.

3. **Versioning Policy**:
   - API specifications are versioned explicitly (`/v1/`, `/v2/`).
   - Breaking changes (field removals, type changes) REQUIRE a major version bump. Additions of optional fields are allowed in minor versions (`v1.1`).

4. **Backward Compatibility Guarantee**:
   Old contract versions must remain supported for a deprecation period of at least 6 months before retirement.
