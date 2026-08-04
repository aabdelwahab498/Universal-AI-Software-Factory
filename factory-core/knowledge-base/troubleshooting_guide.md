# Factory Troubleshooting & Diagnostic Guide

Common issue resolution steps across factory environments:

## 1. OpenAPI Contract Mismatch
- **Symptom**: Frontend / Mobile HTTP request returns 400 Bad Request or fails deserialization.
- **Resolution**:
  1. Inspect OpenAPI contract in `contracts/api-contracts/v1/openapi.yaml`.
  2. Verify Backend/AI DTO class definitions against contract fields.
  3. Re-run QA Agent contract validation suite.

## 2. Flutter Web Preview Failures
- **Symptom**: `flutter run -d chrome` fails to launch or build.
- **Resolution**:
  1. Verify Flutter SDK is on system PATH (`flutter doctor`).
  2. Ensure Chrome browser is installed.
  3. Clear Flutter build cache: `flutter clean && flutter pub get`.

## 3. EF Core Migration Conflicts
- **Symptom**: `dotnet ef database update` fails with pending migration mismatch.
- **Resolution**:
  1. Inspect `DATABASE_MAP.md` for target schema state.
  2. Verify migration history table in database (`__EFMigrationsHistory`).
  3. Remove unapplied corrupted migration and regenerate via Database Agent.
