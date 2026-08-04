# API Catalog & Mapping

All endpoints listed must match contract specifications in `contracts/api-contracts/v1/`.

## Service Endpoints

### 1. Auth & Core User Service (`/api/v1/auth`)
- **Backend Service**: ASP.NET Core API
- **Authentication**: None for public endpoints; Bearer JWT for protected endpoints.

| Method | Endpoint | Description | Request DTO | Response DTO | Auth Required |
|---|---|---|---|---|---|
| `POST` | `/api/v1/auth/login` | Authenticate user credentials | `LoginRequest` | `AuthTokenResponse` | No |
| `POST` | `/api/v1/auth/refresh` | Refresh JWT access token | `RefreshTokenRequest` | `AuthTokenResponse` | No |
| `GET` | `/api/v1/auth/me` | Fetch current user profile | None | `UserProfileResponse` | Yes |

### 2. AI Intelligence Service (`/api/v1/ai`)
- **AI Service**: Python FastAPI

| Method | Endpoint | Description | Request DTO | Response DTO | Auth Required |
|---|---|---|---|---|---|
| `POST` | `/api/v1/ai/query` | RAG augmented generation query | `AIQueryRequest` | `AIQueryResponse` | Yes |
| `POST` | `/api/v1/ai/ocr` | Process document image to text | `OCRRequest` | `OCRResponse` | Yes |
