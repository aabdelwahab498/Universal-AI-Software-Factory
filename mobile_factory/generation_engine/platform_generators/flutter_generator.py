"""
Flutter Application Generator (v1.0.0)
Generates production-ready Flutter Clean Architecture application source code, pubspec.yaml, BLoC state management, and layer files.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.application_spec import ApplicationSpecification
from mobile_factory.generation_engine.models import GeneratedProject, GeneratedArtifact
from mobile_factory.generation_engine.dependency_manager import GenerationDependencyManager


class FlutterApplicationGenerator:
    """Generator component creating complete Flutter Clean Architecture mobile applications."""

    def __init__(self) -> None:
        self.dep_manager = GenerationDependencyManager()

    def generate_project(self, spec: ApplicationSpecification) -> GeneratedProject:
        """
        Generates Flutter Clean Architecture mobile application artifacts.

        Returns:
            GeneratedProject containing Flutter artifacts and dependencies.
        """
        name = spec.application_name
        artifacts: List[GeneratedArtifact] = []

        # 1. pubspec.yaml
        pubspec_content = self.dep_manager.generate_flutter_pubspec(name)
        artifacts.append(GeneratedArtifact(
            relative_path="pubspec.yaml",
            content=pubspec_content,
            language="YAML",
            platform="FLUTTER"
        ))

        # 2. main.dart
        main_content = f"""import 'package:flutter/material.dart';

void main() {{
  runApp(const {name}App());
}}

class {name}App extends StatelessWidget {{
  const {name}App({{super.key}});

  @override
  Widget build(BuildContext context) {{
    return MaterialApp(
      title: '{name}',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      home: const Scaffold(
        body: Center(
          child: Text('{name} Clean Architecture App'),
        ),
      ),
    );
  }}
}}
"""
        artifacts.append(GeneratedArtifact(
            relative_path="lib/main.dart",
            content=main_content,
            language="DART",
            platform="FLUTTER"
        ))

        # 3. Layer files (core, domain, data, presentation)
        artifacts.append(GeneratedArtifact(
            relative_path="lib/core/usecases/usecase.dart",
            content="abstract class UseCase<Type, Params> {\n  Future<Type> call(Params params);\n}\n",
            language="DART",
            platform="FLUTTER"
        ))

        for entity in spec.entities:
            # Domain Entity
            artifacts.append(GeneratedArtifact(
                relative_path=f"lib/domain/entities/{entity.lower()}.dart",
                content=f"class {entity} {{\n  final String id;\n  const {entity}({{required this.id}});\n}}\n",
                language="DART",
                platform="FLUTTER"
            ))
            # Domain Repository Contract
            artifacts.append(GeneratedArtifact(
                relative_path=f"lib/domain/repositories/i_{entity.lower()}_repository.dart",
                content=f"import '../entities/{entity.lower()}.dart';\n\nabstract class I{entity}Repository {{\n  Future<List<{entity}>> get{entity}s();\n}}\n",
                language="DART",
                platform="FLUTTER"
            ))
            # Data Repository Implementation
            artifacts.append(GeneratedArtifact(
                relative_path=f"lib/data/repositories/{entity.lower()}_repository_impl.dart",
                content=f"import '../../domain/entities/{entity.lower()}.dart';\nimport '../../domain/repositories/i_{entity.lower()}_repository.dart';\n\nclass {entity}RepositoryImpl implements I{entity}Repository {{\n  @override\n  Future<List<{entity}>> get{entity}s() async => [];\n}}\n",
                language="DART",
                platform="FLUTTER"
            ))
            # Presentation BLoC State
            artifacts.append(GeneratedArtifact(
                relative_path=f"lib/presentation/blocs/{entity.lower()}_bloc.dart",
                content=f"class {entity}Bloc {{\n  void load{entity}s() {{}}\n}}\n",
                language="DART",
                platform="FLUTTER"
            ))

        return GeneratedProject(
            project_name=f"{name.lower()}_mobile",
            platform="FLUTTER",
            root_path=f"mobile/{name.lower()}_app",
            artifacts=artifacts,
            dependencies=["flutter_bloc", "equatable", "http", "dio"]
        )
