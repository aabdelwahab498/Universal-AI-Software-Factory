# Database Schema & Mapping

## Primary Relational Database (PostgreSQL / SQL Server)

### Entity Relationship Summary
```
+------------------+         1:N         +------------------+
|      Users       | ------------------> |      Orders      |
+------------------+                     +------------------+
        |                                         |
        | 1:N                                     | 1:N
        v                                         v
+------------------+                     +------------------+
|   UserProfiles   |                     |    OrderItems    |
+------------------+                     +------------------+
```

### Table Definitions

#### `Users` Table
- `Id` (UUID / bigint, PK)
- `Email` (nvarchar(255), Unique, Indexed)
- `PasswordHash` (nvarchar(500))
- `CreatedAt` (Timestamp UTC)
- `UpdatedAt` (Timestamp UTC)

## Vector Database (Chroma / Qdrant / PgVector)
- **Collection Name**: `project_embeddings_v1`
- **Metric**: Cosine Distance
- **Dimensions**: 1536 (OpenAI / Gemini embedding format)
