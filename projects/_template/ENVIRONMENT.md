# Environment & Configuration Specification

## Environment Profiles

### 1. Local Development (`.env.local`)
- `ASPNETCORE_ENVIRONMENT`: `Development`
- `DATABASE_CONNECTION`: `Server=localhost;Database=ProjectDb_Dev;User Id=sa;Password=YourPassword123!;TrustServerCertificate=True;`
- `REDIS_CONNECTION`: `localhost:6379`
- `AI_SERVICE_URL`: `http://localhost:8000`
- `API_GATEWAY_URL`: `http://localhost:8080`

### 2. Staging (`.env.staging`)
- `ASPNETCORE_ENVIRONMENT`: `Staging`
- `DATABASE_CONNECTION`: Managed Cloud DB Staging Instance
- `AI_SERVICE_URL`: `http://staging-ai-service:8000`

### 3. Production (`.env.production`)
- Secrets must be injected securely via Cloud Key Vault / Environment Variables. NEVER commit secrets to source control!

## Required Third-Party API Keys
- `OPENAI_API_KEY` / `GEMINI_API_KEY`: Required by AI Service.
- `JWT_SECRET_KEY`: Minimum 256-bit cryptographically secure string for Backend token signing.
