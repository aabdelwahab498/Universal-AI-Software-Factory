# Universal Coding Standards

## 1. Frontend Standards (React / TypeScript)
- **Language**: Strict TypeScript (`tsconfig.json` with `"strict": true`).
- **Formatting**: ESLint + Prettier.
- **Naming Conventions**:
  - Components: PascalCase (`UserProfileCard.tsx`).
  - Hooks: camelCase starting with `use` (`useAuthentication.ts`).
  - Functions / Variables: camelCase (`fetchUserData`).
  - Constants: UPPER_SNAKE_CASE (`MAX_RETRY_COUNT`).
- **Logic Isolation**: Components must focus strictly on UI rendering and state hooks. API calls must be encapsulated inside custom hooks or service client abstractions.

## 2. Backend Standards (ASP.NET Core / C#)
- **Language**: C# 12+ / .NET 8+.
- **Formatting**: Standard .NET C# coding guidelines (`dotnet format`).
- **Naming Conventions**:
  - Classes / Methods / Interfaces / Properties: PascalCase (`UserService`, `GetByIdAsync`, `IUserRepository`).
  - Interfaces must be prefixed with `I`.
  - Local Variables / Parameters: camelCase (`userId`, `request`).
- **Asynchronous Programming**: All I/O bound methods must be `async` and append `Async` to method names.

## 3. AI Factory Standards (Python / FastAPI)
- **Language**: Python 3.11+.
- **Formatting**: Black + Flake8 + Ruff.
- **Naming Conventions**:
  - Modules / Files: snake_case (`rag_pipeline.py`).
  - Classes: PascalCase (`EmbeddingService`).
  - Functions / Variables: snake_case (`compute_embeddings`).
- **Type Annotations**: All function signatures must include Python type hints (`def process_query(query: str) -> QueryResult:`).

## 4. Mobile Standards (Flutter / Dart)
- **Language**: Dart 3+.
- **Formatting**: `dart format`.
- **Naming Conventions**:
  - Files: snake_case (`user_profile_screen.dart`).
  - Classes / Widgets: PascalCase (`UserProfileScreen`).
  - Variables / Methods: camelCase (`loadProfile`).
