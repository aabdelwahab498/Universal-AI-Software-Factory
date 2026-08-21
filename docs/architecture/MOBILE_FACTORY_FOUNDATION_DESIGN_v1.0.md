# Mobile Factory Foundation Design & Skeleton Specification v1.0
## Universal AI Software Factory Enterprise Architecture Document

```
Document Version: 1.0.0
Status: APPROVED ARCHITECTURE DESIGN
Target Subsystem: Universal AI Software Factory — Mobile Factory (mobile_factory/)
Target Frameworks: Flutter 3.x / Dart 3.x (Android & iOS)
Author: Principal Software Architect, Universal AI Software Factory
Date: August 6, 2026
```

---

## 1. Mobile Factory Internal Architecture

The **Mobile Factory** is structured into eight decoupled, single-responsibility architectural layers. Each layer exposes abstract contracts and communicates via standardized domain models.

```mermaid
graph TD
    subgraph Mobile Factory Subsystem Architecture
        MC[1. Mobile Core Layer] --> AL[2. Analysis Layer]
        MC --> PL[3. Parsing Layer]
        AL --> IL[4. Intelligence Layer]
        PL --> IL
        IL --> GL[5. Generation Layer]
        GL --> VL[6. Validation Layer]
        VL --> TL[7. Testing Layer]
        TL --> DL[8. Deployment Layer]
    end

    subgraph External Factory Contracts
        IC[Intelligence Core] --> MC
        BF[Backend Factory] -- OpenAPI Specs --> IL
        IF[Integration Factory] -- Shared Schemas --> GL
    end
```

### Layer Definitions

| # | Architectural Layer | Primary Responsibility |
|---|---------------------|------------------------|
| **1** | **Mobile Core Layer (`core/`)** | Central orchestration engine, session lifecycle management, configuration registry, and context propagation. |
| **2** | **Analysis Layer (`analyzers/`, `detectors/`)** | Top-level project inspection, SDK version detection, `pubspec.yaml` dependency auditing, and package topology categorization. |
| **3** | **Parsing Layer (`parsers/`)** | Source-code AST parsing of Dart classes, Flutter widget trees, annotations, and file layout definitions. |
| **4** | **Intelligence Layer (`models/`, `agents/`)** | Domain model synthesis, architectural pattern recognition (Clean Arch vs Feature-Based), state management reasoning, and agent orchestration. |
| **5** | **Generation Layer (`generators/`, `templates/`)** | Autonomous synthesis of Flutter UI screens, atomic widgets, Dio/Retrofit HTTP clients, repositories, Riverpod/BLoC state providers, and GoRouter route definitions. |
| **6** | **Validation Layer (`validators/`)** | Static rules enforcement, Clean Architecture boundary checks, OWASP Mobile security audits, and widget tree structure validation. |
| **7** | **Testing Layer (`tests/`)** | Autonomous generation and execution of `flutter_test` unit tests, `mocktail` mocks, `WidgetTester` UI tests, and `integration_test` E2E flows. |
| **8** | **Deployment Layer (`deployment/`)** | Native build orchestration for Android (APK/AAB) and iOS (IPA), fastlane CI/CD integration, and Firebase ecosystem configuration. |

---

## 2. Proposed Folder Structure

The complete folder layout for `mobile_factory/` is designed to mirror the modular architecture of existing frozen factory subsystems:

```
mobile_factory/
├── __init__.py
├── mobile_engine.py                # Master facade coordinating all 8 internal layers
├── core/
│   ├── __init__.py
│   ├── mobile_context.py           # Execution session state & global options
│   ├── mobile_registry.py          # Component & capability registry
│   └── mobile_exceptions.py        # Domain-specific factory exceptions
├── contracts/
│   ├── __init__.py
│   ├── analyzer_contract.py        # MobileProjectAnalyzer interface
│   ├── parser_contract.py          # DartParser & FlutterWidgetParser interfaces
│   ├── detector_contract.py        # FlutterArchitectureDetector & StateManagementDetector interfaces
│   ├── generator_contract.py       # MobileCodeGenerator interface
│   └── validator_contract.py       # MobileValidator interface
├── models/
│   ├── __init__.py
│   ├── project_profile.py          # MobileProjectProfile & FlutterProjectMetadata
│   ├── architecture_profile.py     # ArchitectureProfile & StateManagementProfile
│   ├── api_profile.py              # ApiContractProfile & EndpointSpec
│   └── generation_models.py        # GenerationRequest & GenerationResult
├── analyzers/
│   ├── __init__.py
│   ├── project_analyzer.py         # Concrete implementation of MobileProjectAnalyzer
│   └── dependency_auditor.py       # Pubspec dependency scanner & auditor
├── parsers/
│   ├── __init__.py
│   ├── dart_ast_parser.py          # Dart 3.x AST parser implementation
│   └── widget_tree_parser.py       # Flutter Widget hierarchy parser
├── detectors/
│   ├── __init__.py
│   ├── architecture_detector.py    # Clean Arch / Feature-Based / MVVM / MVC detector
│   └── state_management_detector.py# Riverpod / BLoC / Cubit / Provider detector
├── generators/
│   ├── __init__.py
│   ├── ui_generator.py             # Screen & atomic widget generator
│   ├── data_generator.py           # Model, DTO & repository generator
│   ├── state_generator.py          # Riverpod / BLoC state provider generator
│   ├── api_client_generator.py     # Dio + Retrofit client generator
│   └── navigation_generator.py     # GoRouter navigation generator
├── templates/
│   ├── __init__.py
│   ├── clean_arch/                 # Clean Architecture Flutter code templates
│   ├── feature_based/              # Feature-Based Flutter code templates
│   └── common/                     # Core utilities & base widgets templates
├── agents/
│   ├── __init__.py
│   ├── mobile_analyzer_agent.py    # AI Mobile Analyzer Agent
│   ├── flutter_architect_agent.py  # AI Flutter Architect Agent
│   ├── mobile_generator_agent.py   # AI Mobile Code Generator Agent
│   ├── mobile_quality_agent.py     # AI Mobile Testing & Quality Agent
│   └── mobile_security_agent.py    # AI Mobile Security Audit Agent
├── validators/
│   ├── __init__.py
│   ├── architecture_validator.py   # Clean Architecture boundary validator
│   ├── security_validator.py       # OWASP Mobile Security & storage auditor
│   └── widget_validator.py         # Flutter Widget tree health validator
├── tests/
│   ├── __init__.py
│   ├── test_project_analyzer.py    # Unit tests for Analyzer layer
│   ├── test_dart_parser.py         # Unit tests for Parser layer
│   ├── test_architecture_detector.py # Unit tests for Detector layer
│   └── test_code_generator.py      # Unit tests for Generator layer
├── deployment/
│   ├── __init__.py
│   ├── android_builder.py          # Gradle APK & AAB builder bridge
│   ├── ios_builder.py              # Xcodebuild IPA builder bridge
│   └── fastlane_integrator.py      # Fastlane store deployment automation
└── docs/
    └── MOBILE_FACTORY_FOUNDATION_DESIGN_v1.0.md
```

### Folder Responsibilities Summary

- `core/`: Governs session lifecycle, state management within the factory runtime, and configuration defaults.
- `contracts/`: Pure abstract base classes and interfaces defining formal inputs/outputs for all factory modules.
- `models/`: Strictly typed data structures representing project topologies, architectural profiles, and generation payloads.
- `analyzers/`: Inspects existing or target Flutter repositories, reading `pubspec.yaml`, lockfiles, and project structures.
- `parsers/`: Language parsing engine processing Dart 3.x source files and extracting AST symbols.
- `detectors/`: Heuristic engines identifying high-level software patterns (Clean Architecture, Feature-Based, Riverpod, BLoC).
- `generators/`: Code synthesis engines emitting production-grade Dart and Flutter source files.
- `templates/`: Parametric, boilerplate code templates for repetitive Flutter artifacts.
- `agents/`: Autonomous LLM-driven agents orchestrating specialized reasoning tasks.
- `validators/`: Quality and compliance checkers verifying structural integrity and security posture before release.
- `tests/`: Internal unit and integration tests verifying Mobile Factory reliability.
- `deployment/`: Automation bridges interfacing with native SDK build tools (Gradle, Xcode, Fastlane).
- `docs/`: Technical specifications and architectural governance documentation.

---

## 3. Core Contracts

The Mobile Factory defines formal abstract contracts (interfaces) for all key system components.

### 3.1 `MobileProjectAnalyzer` Contract
- **Responsibility**: Inspects a Flutter codebase directory and returns a unified `MobileProjectProfile`.
- **Input**: `repo_path: Path`, `options: Dict[str, Any]`
- **Output**: `MobileProjectProfile`
- **Dependencies**: `DependencyAuditor`, `pubspec.yaml` parser

```python
class IMobileProjectAnalyzer(ABC):
    @abstractmethod
    def analyze_project(self, repo_path: Path) -> MobileProjectProfile:
        """Inspects target directory and generates comprehensive mobile project profile."""
        pass
```

### 3.2 `DartParser` Contract
- **Responsibility**: Parses Dart 3.x source code files to discover AST symbols, annotations, and dependencies.
- **Input**: `file_path: Path`, `source_code: str`
- **Output**: `ParsedDartFile` (contains classes, records, functions, annotations, imports)
- **Dependencies**: Native Dart analyzer service or fallback regex AST engine

```python
class IDartParser(ABC):
    @abstractmethod
    def parse_source(self, source_code: str, file_path: Optional[Path] = None) -> ParsedDartFile:
        """Parses Dart source code into AST symbol abstractions."""
        pass
```

### 3.3 `FlutterArchitectureDetector` Contract
- **Responsibility**: Analyzes project directory layouts and class inheritance to determine the architectural pattern.
- **Input**: `directory_structure: Dict[str, Any]`, `parsed_files: List[ParsedDartFile]`
- **Output**: `ArchitectureProfile` (Pattern type, confidence score, layer mappings)
- **Dependencies**: `IDartParser`

```python
class IFlutterArchitectureDetector(ABC):
    @abstractmethod
    def detect_architecture(self, dir_structure: Dict[str, Any]) -> ArchitectureProfile:
        """Determines if project follows Clean Architecture, Feature-Based, MVVM, or MVC."""
        pass
```

### 3.4 `StateManagementDetector` Contract
- **Responsibility**: Identifies active state management frameworks and state notification mechanisms.
- **Input**: `dependencies: List[str]`, `parsed_files: List[ParsedDartFile]`
- **Output**: `StateManagementProfile` (Framework: Riverpod/BLoC/Cubit/Provider, active state models)
- **Dependencies**: `DependencyAuditor`

```python
class IStateManagementDetector(ABC):
    @abstractmethod
    def detect_state_management(self, dependencies: List[str]) -> StateManagementProfile:
        """Identifies state management choice and structural patterns."""
        pass
```

### 3.5 `MobileCodeGenerator` Contract
- **Responsibility**: Synthesizes complete Flutter application code files matching specified architecture and state models.
- **Input**: `request: GenerationRequest`
- **Output**: `GenerationResult` (Dictionary of relative file paths to generated source strings)
- **Dependencies**: `UIGenerator`, `DataGenerator`, `StateGenerator`, `NavigationGenerator`

```python
class IMobileCodeGenerator(ABC):
    @abstractmethod
    def generate_application(self, request: GenerationRequest) -> GenerationResult:
        """Executes full code generation pipeline for Flutter mobile app."""
        pass
```

### 3.6 `MobileValidator` Contract
- **Responsibility**: Validates generated code against Clean Architecture rules, OWASP Mobile security standards, and Flutter compilation constraints.
- **Input**: `generation_result: GenerationResult`, `architecture_profile: ArchitectureProfile`
- **Output**: `ValidationReport` (Pass/Fail status, diagnostic list, security findings)
- **Dependencies**: `ArchitectureValidator`, `SecurityValidator`

```python
class IMobileValidator(ABC):
    @abstractmethod
    def validate_generation(self, result: GenerationResult) -> ValidationReport:
        """Validates generated code for compilation soundness, architecture boundaries, and security."""
        pass
```

---

## 4. Domain Models

The Mobile Factory utilizes strongly typed domain models to encapsulate system state:

```
+-----------------------------------------------------------------------+
|                        MOBILE FACTORY DOMAIN MODELS                    |
+-----------------------------------------------------------------------+
|                                                                       |
|  1. MobileProjectProfile       --> Full topological map of Flutter app|
|  2. FlutterProjectMetadata     --> SDK versions, packages, platforms  |
|  3. ArchitectureProfile        --> Pattern type, layers, boundaries   |
|  4. StateManagementProfile     --> Framework (Riverpod/BLoC), providers|
|  5. ApiContractProfile         --> Endpoints, DTO models, auth config |
|  6. GenerationRequest          --> Target spec, architecture, screens |
|  7. GenerationResult           --> Generated files map, metrics, status|
|                                                                       |
+-----------------------------------------------------------------------+
```

### Model Specifications

1. **`FlutterProjectMetadata`**:
   - `flutter_version: str` — e.g. `"3.19.0"`
   - `dart_version: str` — e.g. `"3.3.0"`
   - `supported_platforms: List[str]` — `["android", "ios"]`
   - `dependencies: Dict[str, str]` — Map of package name to version constraint
   - `dev_dependencies: Dict[str, str]` — Map of dev dependencies

2. **`ArchitectureProfile`**:
   - `pattern_type: str` — `CLEAN_ARCHITECTURE | FEATURE_BASED | MVVM | MVC`
   - `confidence_score: float` — Range `0.0` to `1.0`
   - `layer_paths: Dict[str, str]` — e.g. `{"domain": "lib/domain", "data": "lib/data"}`
   - `is_valid: bool` — Indicates whether boundaries are intact

3. **`StateManagementProfile`**:
   - `primary_framework: str` — `RIVERPOD | BLOC | CUBIT | PROVIDER | GETX`
   - `uses_codegen: bool` — `True` if `@riverpod` or `@freezed` is active
   - `state_classes: List[str]` — List of identified state notifier / BLoC classes

4. **`ApiContractProfile`**:
   - `base_url: str` — Base API endpoint URL
   - `endpoints: List[EndpointSpec]` — List of paths, HTTP methods, and DTO types
   - `auth_type: str` — `BEARER_JWT | OAUTH2 | API_KEY`

5. **`MobileProjectProfile`**:
   - `repo_path: str` — Absolute filesystem path
   - `metadata: FlutterProjectMetadata` — SDK and package metadata
   - `architecture: ArchitectureProfile` — Structural architecture profile
   - `state_management: StateManagementProfile` — Active state management profile
   - `file_count: int` — Total Dart and config file count

6. **`GenerationRequest`**:
   - `project_name: str` — Name of the app (e.g. `"inventory_mobile"`)
   - `target_architecture: str` — `CLEAN_ARCHITECTURE | FEATURE_BASED`
   - `state_management: str` — `RIVERPOD | BLOC`
   - `api_contract: ApiContractProfile` — Ingested backend OpenAPI spec
   - `screens_spec: List[Dict[str, Any]]` — Screen layouts and navigation specs

7. **`GenerationResult`**:
   - `success: bool` — Status flag
   - `generated_files: Dict[str, str]` — Map of relative file paths to generated Dart code
   - `total_lines_generated: int` — Metrics summary
   - `diagnostics: List[str]` — Generation warnings or notices

---

## 5. Agent Architecture

The Mobile Factory deploys five specialized AI Agents that collaborate during execution.

```mermaid
graph TD
    UserReq[Generation Task Request] --> MAA[1. Mobile Analyzer Agent]
    MAA --> FAA[2. Flutter Architect Agent]
    FAA --> MGA[3. Mobile Generator Agent]
    MGA --> MQA[4. Mobile Quality Agent]
    MGA --> MSA[5. Mobile Security Agent]
    MQA --> Release[Certified Mobile Candidate]
    MSA --> Release
```

### Agent Specifications & Interactions

| Agent Name | Role & Responsibility | Primary Input | Primary Output | Inter-Agent Interactions |
|------------|-----------------------|---------------|----------------|--------------------------|
| **1. Mobile Analyzer Agent** | Audits target project topology, dependencies, and code structure. | Project Path / `pubspec.yaml` | `MobileProjectProfile` | Passes profile to Flutter Architect Agent. |
| **2. Flutter Architect Agent** | Synthesizes Clean Architecture layer specifications, route graphs, and Riverpod/BLoC state models. | `MobileProjectProfile` & Business Requirements | `MobileArchitectureSpec` | Consumes Analyzer profile; passes design spec to Generator Agent. |
| **3. Mobile Generator Agent** | Generates compilable Dart 3.x and Flutter 3.x source files for UI, Data, State, and Navigation. | `MobileArchitectureSpec` & OpenAPI Contract | `GenerationResult` (Source Files) | Consumes Architect spec; passes generated source files to Quality & Security Agents. |
| **4. Mobile Quality Agent** | Synthesizes `flutter_test`, `mocktail`, and `integration_test` suites and evaluates coverage. | `GenerationResult` | `TestExecutionReport` (Coverage ≥ 85%) | Validates Generator output; triggers re-generation if tests fail. |
| **5. Mobile Security Agent** | Audits secure local storage (`flutter_secure_storage`), SSL pinning, permissions, and hardcoded secrets. | `GenerationResult` & Platform Manifests | `MobileSecurityReport` | Audits Generator output; flags OWASP Mobile vulnerabilities for remediation. |

---

## 6. Integration Contracts

The Mobile Factory interfaces with other factories through versioned API schemas and asynchronous event topics.

```mermaid
sequenceDiagram
    participant BF as Backend Factory
    participant IF as Integration Factory
    participant MF as Mobile Factory
    participant AIF as AI Factory

    BF->>IF: Publish OpenAPI 3.1 Spec (Backend Endpoints)
    IF->>MF: Emit Event: `contract.backend.published` (Payload: OpenAPI JSON)
    MF->>MF: Mobile API Generator parses spec into Retrofit/Dio Clients & DTOs
    AIF->>MF: Provide Mobile RAG / On-Device LLM Prompts & Configurations
    MF->>MF: Synthesize Flutter App with Backend Repositories & AI Features
```

### Inter-Factory Schemas & Events

1. **`contract.backend.published` Event**:
   - Emitted by Backend Factory / Integration Factory upon backend compilation.
   - Payload contains full OpenAPI 3.1 JSON schema, base URL, and authentication schemes.

2. **`contract.mobile.generated` Event**:
   - Emitted by Mobile Factory upon successful code synthesis and test verification.
   - Payload contains `GenerationResult` metadata, test coverage metrics, and generated Flutter client artifact hashes.

---

## 7. Technology Decisions

The following technology stack is explicitly approved for all generated Flutter applications:

```
+------------------------------------------------------------------------+
|                  APPROVED MOBILE FACTORY TECH STACK                     |
+------------------------------------------------------------------------+
|                                                                        |
|  * Core Framework:        Flutter 3.19+ / Dart 3.3+                     |
|  * Networking:            Dio 5.4+ & Retrofit 4.1+                     |
|  * Serialization:         Freezed 2.4+ & json_serializable 6.7+        |
|  * State Management:      Phase 1: Riverpod 2.5+ (Notifier/AsyncValue) |
|                           Phase 2: BLoC 8.1+ / Cubit                   |
|  * Routing:               GoRouter 13.2+ (Declarative Routing)         |
|  * Testing:               flutter_test, mocktail 1.0+, integration_test|
|  * Secure Storage:        flutter_secure_storage 9.0+                  |
|  * Native Builders:       Gradle 8.x (Android), Xcode 15+ (iOS)        |
|                                                                        |
+------------------------------------------------------------------------+
```

---

## 8. Quality Gates

Before any generated Flutter mobile application is certified, it must pass five mandatory validation checkpoints:

```mermaid
graph LR
    Gen[Generated Flutter Code] --> QG1[1. Architecture Gate]
    QG1 --> QG2[2. Compilation Gate]
    QG2 --> QG3[3. Security Gate]
    QG3 --> QG4[4. Testing & Coverage Gate]
    QG4 --> QG5[5. Build Gate]
    QG5 --> Cert[Certified Production Candidate]
```

### Quality Gate Checkpoints

1. **Architecture Validation Gate**:
   - Enforces zero UI framework imports inside `domain/` layer.
   - Verifies that all repositories in `domain/` are abstract interfaces implemented in `data/`.
2. **Compilation Validation Gate**:
   - Verifies that `dart analyze` returns zero errors and zero warnings on generated code.
3. **Security Validation Gate**:
   - Verifies zero hardcoded API keys, JWT tokens, or passwords in Dart code.
   - Checks that sensitive data uses `flutter_secure_storage`.
4. **Testing & Coverage Gate**:
   - Requires 100% test pass rate across unit, widget, and integration tests.
   - Requires `code_coverage >= 85.0%`.
5. **Build Validation Gate**:
   - Verifies successful execution of `flutter build apk --debug` and compilation syntax validation for iOS targets.

---

## 9. Implementation Roadmap

Development of the Mobile Factory itself proceeds in six structured phases:

```
Phase 1: Foundation Skeleton  (Directory structure, Core interfaces & Domain Models)
   |
Phase 2: Analyzer Engine      (MobileProjectAnalyzer, Pubspec Auditor & Topology Scanner)
   |
Phase 3: Dart Intelligence    (Dart 3.x AST Parser & Pattern Detectors)
   |
Phase 4: Flutter Generator    (UI, Data, Riverpod/BLoC State & GoRouter Generators)
   |
Phase 5: Testing & DevOps     (Mobile Testing Factory & Android/iOS Build Bridges)
   |
Phase 6: Production Cert      (End-to-End Validation Benchmark & Version 1.0 Release)
```

| Phase | Target Deliverables | Key Output Artifacts |
|-------|---------------------|----------------------|
| **Phase 1: Foundation Skeleton** | Core package structure, contracts, domain models, master facade stub. | `mobile_factory/core/`, `contracts/`, `models/` |
| **Phase 2: Analyzer Engine** | Project analyzer, package dependency scanner, topology reporter. | `mobile_factory/analyzers/` |
| **Phase 3: Dart Intelligence** | Dart AST parser, Clean Architecture & State Management detectors. | `mobile_factory/parsers/`, `detectors/` |
| **Phase 4: Flutter Generator** | UI screens, widgets, Retrofit HTTP clients, Riverpod/BLoC state generators. | `mobile_factory/generators/`, `templates/` |
| **Phase 5: Testing & DevOps** | `flutter_test` unit/widget generator, Android Gradle & iOS Xcode bridges. | `mobile_factory/tests/`, `deployment/` |
| **Phase 6: Certification** | End-to-end benchmark validation across 5 mobile applications. | `validation_reports/mobile_generalization_report.md` |

---

## 10. Document Revisions & Sign-off

| Version | Date | Change Summary | Author | Approval Status |
|---------|------|----------------|--------|-----------------|
| **1.0.0** | August 6, 2026 | Initial Mobile Factory Foundation Design & Skeleton Specification. | Principal Software Architect | APPROVED & ARCHITECTURALLY SEALED |
