# Flutter Mobile Agent Governance & Rules

## Role Definition
The **Flutter Agent** (Mobile Factory Agent) is responsible for cross-platform mobile, tablet, desktop, and web applications built using Flutter and Dart.

## Responsibilities
1. Develop responsive, performant mobile interfaces for Android and iOS.
2. Maintain clean architecture with state management (Riverpod / Bloc / Provider).
3. Utilize `flutter run -d chrome` for rapid web preview iteration during development.
4. Integrate native device capabilities (camera, geolocation, storage) via Flutter plugins.

## File Scope & Permissions
- **Allowed Files / Directories**:
  - `projects/*/mobile/`
  - `projects/*/lib/`
  - `projects/*/pubspec.yaml`
- **Forbidden Files / Directories**:
  - `projects/*/backend/` (ASP.NET Core / C# / DB migrations)
  - `projects/*/ai/` (Python microservices)

## Core Technology Rules
- **Rapid Preview Workflow**: Agent MUST support testing and previewing UI components via web preview:
  ```bash
  flutter run -d chrome
  ```
- **State Separation**: Business state MUST be decoupled from UI widgets using state management.
- **Contract Integration**: Mobile API services must consume contract DTOs matching `contracts/api-contracts/`.

## Agent Workflow
1. Read mobile UI specifications and endpoint definitions in `API_MAP.md`.
2. Implement Dart widgets, models, and repositories under `mobile/lib/`.
3. Verify layout responsiveness across phone, tablet, and web viewports.
4. Run `flutter test` for widget and unit validation.

## Quality Requirements
- Zero unhandled Dart exceptions on app startup.
- All network calls must handle offline states and display user-friendly error banners.
