# Inter-Factory Communication Protocol

## Communication Boundaries

```
+------------------+         REST / OpenAPI         +------------------+
| Frontend Factory | -----------------------------> |  Backend Factory |
+------------------+                                +------------------+
                                                             |
+------------------+         REST / OpenAPI                  | Internal HTTP / gRPC
|  Mobile Factory  | -------------------------------+         |
+------------------+                                |         v
                                                    v +------------------+
                                                      |    AI Factory    |
                                                      +------------------+
```

## Mandatory Communication Rules

1. **No Direct Storage Access Across Factories**:
   - Frontend and Mobile factories CANNOT connect directly to SQL Server, PostgreSQL, or Redis.
   - AI Factory manages vector databases; Backend Factory manages relational databases.

2. **OpenAPI Schema Contract Enforcement**:
   - HTTP payloads sent across factory boundaries MUST pass validation against OpenAPI specs in `contracts/api-contracts/`.
   - Backward breaking payload changes are strictly forbidden without version bumping (`v1` to `v2`).

3. **Gateway Routing**:
   - External clients (Frontend and Mobile) access services exclusively through the Infrastructure Gateway (Nginx reverse proxy).
