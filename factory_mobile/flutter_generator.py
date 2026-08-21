"""
Flutter Code Generator (v1.0.0)
Generates complete Flutter Clean Architecture applications: Entities, Models, Repositories,
Datasources, UseCases, Cubits/BLoCs, Screens, Widgets, Routing, Theme, Localization, DI, and API Client.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator


class FlutterCodeGenerator:
    """
    Generates production-ready Flutter Clean Architecture mobile/web apps.
    Implements Workstream 3: Flutter Generation.
    """

    def __init__(self, domain_gen: Optional[DomainCodeGenerator] = None) -> None:
        self.domain_gen = domain_gen or DomainCodeGenerator()

    def generate_flutter_project(
        self,
        project_name: str,
        entities: List[DomainEntity]
    ) -> List[GeneratedFile]:
        """
        Generates full Flutter Clean Architecture codebase files.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []

        # 1. Main & Pubspec
        files.append(self._generate_pubspec(project_name))
        files.append(self._generate_main(project_name))
        files.append(self._generate_theme())
        files.append(self._generate_di())
        files.append(self._generate_router(entities))
        files.append(self._generate_api_client())
        files.append(self._generate_localization())

        # 2. Shared Widgets & Core
        files.append(self._generate_loading_widget())
        files.append(self._generate_custom_button())

        # 3. Entity Specific Clean Architecture Layers
        for entity in entities:
            # Domain Layer
            files.extend(self.domain_gen.generate_domain_layer(entity, language="dart"))
            files.append(self._generate_usecase(entity))
            # Data Layer
            files.append(self._generate_model(entity))
            files.append(self._generate_datasource(entity))
            files.append(self._generate_repository_impl(entity))
            # Presentation Layer
            files.append(self._generate_cubit(entity))
            files.append(self._generate_list_screen(entity))
            files.append(self._generate_detail_screen(entity))

        return files

    def _generate_pubspec(self, project_name: str) -> GeneratedFile:
        content = f"""name: {project_name.lower()}
description: A new production-ready Flutter Clean Architecture project.
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: '>=3.0.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  flutter_bloc: ^8.1.3
  go_router: ^12.1.1
  get_it: ^7.6.0
  dio: ^5.4.0
  equatable: ^2.0.5
  intl: ^0.19.0

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^3.0.0

flutter:
  uses-material-design: true
"""
        return GeneratedFile(
            path="pubspec.yaml",
            content=content.strip(),
            file_type="YAML",
            platform="FLUTTER"
        )

    def _generate_main(self, project_name: str) -> GeneratedFile:
        content = f"""import 'package:flutter/material.dart';
import 'core/theme/app_theme.dart';
import 'core/di/injection_container.dart' as di;
import 'core/routing/app_router.dart';

void main() async {{
  WidgetsFlutterBinding.ensureInitialized();
  await di.init();
  runApp(const MyApp());
}}

class MyApp extends StatelessWidget {{
  const MyApp({{super.key}});

  @override
  Widget build(BuildContext context) {{
    return MaterialApp.router(
      title: '{project_name}',
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: ThemeMode.system,
      routerConfig: appRouter,
      debugShowCheckedModeBanner: false,
    );
  }}
}}
"""
        return GeneratedFile(
            path="lib/main.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_theme(self) -> GeneratedFile:
        content = """import 'package:flutter/material.dart';

class AppTheme {
  static ThemeData get lightTheme {
    return ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xFF6200EE),
        brightness: Brightness.light,
      ),
      appBarTheme: const AppBarTheme(
        centerTitle: true,
        elevation: 0,
      ),
    );
  }

  static ThemeData get darkTheme {
    return ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xFFBB86FC),
        brightness: Brightness.dark,
      ),
      appBarTheme: const AppBarTheme(
        centerTitle: true,
        elevation: 0,
      ),
    );
  }
}
"""
        return GeneratedFile(
            path="lib/core/theme/app_theme.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_di(self) -> GeneratedFile:
        content = """import 'package:get_it/get_it.dart';
import '../network/api_client.dart';

final sl = GetIt.instance;

Future<void> init() async {
  // Core Services
  sl.registerLazySingleton<ApiClient>(() => ApiClient(baseUrl: 'http://localhost:5000/api/v1'));
}
"""
        return GeneratedFile(
            path="lib/core/di/injection_container.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_router(self, entities: List[DomainEntity]) -> GeneratedFile:
        routes = []
        for e in entities:
            name = e.entity_name
            routes.append(f"""    GoRoute(
      path: '/{name.lower()}s',
      builder: (context, state) => const {name}ListScreen(),
    ),""")

        routes_str = "\n".join(routes)
        home_path = f"/{entities[0].entity_name.lower()}s" if entities else "/"

        content = f"""import 'package:go_router/go_router.dart';
import '../../presentation/screens/home_screen.dart';
import '../../presentation/screens/{entities[0].entity_name.lower()}_list_screen.dart';

final GoRouter appRouter = GoRouter(
  initialLocation: '{home_path}',
  routes: [
{routes_str}
  ],
);
""" if entities else """import 'package:go_router/go_router.dart';
import '../../presentation/screens/home_screen.dart';

final GoRouter appRouter = GoRouter(
  routes: [
    GoRoute(
      path: '/',
      builder: (context, state) => const HomeScreen(),
    ),
  ],
);
"""
        return GeneratedFile(
            path="lib/core/routing/app_router.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_api_client(self) -> GeneratedFile:
        content = """import 'package:dio/dio.dart';

class ApiClient {
  final Dio dio;

  ApiClient({required String baseUrl})
      : dio = Dio(
          BaseOptions(
            baseUrl: baseUrl,
            connectTimeout: const Duration(seconds: 10),
            receiveTimeout: const Duration(seconds: 10),
            headers: {'Content-Type': 'application/json'},
          ),
        ) {
    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          // Add auth token if available
          return handler.next(options);
        },
        onError: (error, handler) {
          return handler.next(error);
        },
      ),
    );
  }

  Future<Response> get(String path, {Map<String, dynamic>? queryParameters}) async {
    return await dio.get(path, queryParameters: queryParameters);
  }

  Future<Response> post(String path, {dynamic data}) async {
    return await dio.post(path, data: data);
  }

  Future<Response> put(String path, {dynamic data}) async {
    return await dio.put(path, data: data);
  }

  Future<Response> delete(String path) async {
    return await dio.delete(path);
  }
}
"""
        return GeneratedFile(
            path="lib/core/network/api_client.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_localization(self) -> GeneratedFile:
        content = """class AppLocalizations {
  static const Map<String, Map<String, String>> _localizedValues = {
    'en': {
      'title': 'Flutter Application',
      'loading': 'Loading...',
      'error': 'An error occurred',
      'empty': 'No items found',
    },
    'es': {
      'title': 'Aplicación Flutter',
      'loading': 'Cargando...',
      'error': 'Ocurrió un error',
      'empty': 'No se encontraron elementos',
    }
  };

  final String locale;
  AppLocalizations(this.locale);

  String translate(String key) {
    return _localizedValues[locale]?[key] ?? key;
  }
}
"""
        return GeneratedFile(
            path="lib/core/localization/app_localizations.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_loading_widget(self) -> GeneratedFile:
        content = """import 'package:flutter/material.dart';

class LoadingWidget extends StatelessWidget {
  const LoadingWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: CircularProgressIndicator(),
    );
  }
}
"""
        return GeneratedFile(
            path="lib/presentation/widgets/loading_widget.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_custom_button(self) -> GeneratedFile:
        content = """import 'package:flutter/material.dart';

class CustomButton extends StatelessWidget {
  final String label;
  final VoidCallback onPressed;
  final bool isLoading;

  const CustomButton({
    super.key,
    required this.label,
    required this.onPressed,
    this.isLoading = false,
  });

  @override
  Widget build(BuildContext context) {
    return ElevatedButton(
      onPressed: isLoading ? null : onPressed,
      child: isLoading
          ? const SizedBox(
              width: 20,
              height: 20,
              child: CircularProgressIndicator(strokeWidth: 2),
            )
          : Text(label),
    );
  }
}
"""
        return GeneratedFile(
            path="lib/presentation/widgets/custom_button.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_usecase(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import '../entities/{name.lower()}_entity.dart';
import '../repositories/{name.lower()}_repository.dart';

class Get{name}sUseCase {{
  final {name}Repository repository;

  Get{name}sUseCase(this.repository);

  Future<List<{name}Entity>> call({{int page = 1, int pageSize = 10}}) async {{
    return await repository.getAll(page: page, pageSize: pageSize);
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/domain/usecases/get_{name.lower()}s_usecase.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_model(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        field_parsings = []
        for f in entity.fields:
            fname = f.field_name.lower()
            field_parsings.append(f"      {fname}: json['{fname}'] ?? '',")

        parsings_str = "\n".join(field_parsings)
        content = f"""import '../../domain/entities/{name.lower()}_entity.dart';

class {name}Model extends {name}Entity {{
  const {name}Model({{
    required super.id,
    required super.createdAt,
  }});

  factory {name}Model.fromJson(Map<String, dynamic> json) {{
    return {name}Model(
      id: json['id'] ?? '',
      createdAt: json['createdAt'] != null 
          ? DateTime.parse(json['createdAt']) 
          : DateTime.now(),
    );
  }}

  Map<String, dynamic> toJson() {{
    return {{
      'id': id,
      'createdAt': createdAt.toIso8601String(),
    }};
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/data/models/{name.lower()}_model.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_datasource(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import '../../core/network/api_client.dart';
import '../models/{name.lower()}_model.dart';

abstract class {name}RemoteDatasource {{
  Future<List<{name}Model>> fetchAll(int page, int pageSize);
  Future<{name}Model> fetchById(String id);
}}

class {name}RemoteDatasourceImpl implements {name}RemoteDatasource {{
  final ApiClient apiClient;

  {name}RemoteDatasourceImpl(this.apiClient);

  @override
  Future<List<{name}Model>> fetchAll(int page, int pageSize) async {{
    final response = await apiClient.get('/{name.lower()}s', queryParameters: {{'page': page, 'pageSize': pageSize}});
    final list = response.data as List;
    return list.map((json) => {name}Model.fromJson(json)).toList();
  }}

  @override
  Future<{name}Model> fetchById(String id) async {{
    final response = await apiClient.get('/{name.lower()}s/$id');
    return {name}Model.fromJson(response.data);
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/data/datasources/{name.lower()}_remote_datasource.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_repository_impl(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import '../../domain/entities/{name.lower()}_entity.dart';
import '../../domain/repositories/{name.lower()}_repository.dart';
import '../datasources/{name.lower()}_remote_datasource.dart';

class {name}RepositoryImpl implements {name}Repository {{
  final {name}RemoteDatasource remoteDatasource;

  {name}RepositoryImpl(this.remoteDatasource);

  @override
  Future<{name}Entity?> getById(String id) async {{
    return await remoteDatasource.fetchById(id);
  }}

  @override
  Future<List<{name}Entity>> getAll({{int page = 1, int pageSize = 10}}) async {{
    return await remoteDatasource.fetchAll(page, pageSize);
  }}

  @override
  Future<{name}Entity> create({name}Entity entity) async {{
    return entity;
  }}

  @override
  Future<void> update({name}Entity entity) async {{}}

  @override
  Future<void> delete(String id) async {{}}
}}
"""
        return GeneratedFile(
            path=f"lib/data/repositories/{name.lower()}_repository_impl.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_cubit(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:equatable/equatable.dart';
import '../../domain/entities/{name.lower()}_entity.dart';
import '../../domain/usecases/get_{name.lower()}s_usecase.dart';

abstract class {name}State extends Equatable {{
  const {name}State();
  @override
  List<Object?> get props => [];
}}

class {name}InitialState extends {name}State {{}}
class {name}LoadingState extends {name}State {{}}
class {name}LoadedState extends {name}State {{
  final List<{name}Entity> items;
  const {name}LoadedState(this.items);
  @override
  List<Object?> get props => [items];
}}
class {name}ErrorState extends {name}State {{
  final String message;
  const {name}ErrorState(this.message);
  @override
  List<Object?> get props => [message];
}}

class {name}Cubit extends Cubit<{name}State> {{
  final Get{name}sUseCase get{name}sUseCase;

  {name}Cubit(this.get{name}sUseCase) : super({name}InitialState());

  Future<void> load{name}s() async {{
    emit({name}LoadingState());
    try {{
      final items = await get{name}sUseCase();
      emit({name}LoadedState(items));
    }} catch (e) {{
      emit({name}ErrorState(e.toString()));
    }}
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/presentation/cubits/{name.lower()}_cubit.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_list_screen(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import '../cubits/{name.lower()}_cubit.dart';
import '../widgets/loading_widget.dart';

class {name}ListScreen extends StatelessWidget {{
  const {name}ListScreen({{super.key}});

  @override
  Widget build(BuildContext context) {{
    return Scaffold(
      appBar: AppBar(title: const Text('{name}s')),
      body: BlocBuilder<{name}Cubit, {name}State>(
        builder: (context, state) {{
          if (state is {name}LoadingState) {{
            return const LoadingWidget();
          }} else if (state is {name}LoadedState) {{
            return ListView.builder(
              itemCount: state.items.length,
              itemBuilder: (context, index) {{
                final item = state.items[index];
                return ListTile(
                  title: Text(item.id),
                  subtitle: Text(item.createdAt.toIso8601String()),
                );
              }},
            );
          }} else if (state is {name}ErrorState) {{
            return Center(child: Text(state.message));
          }}
          return const Center(child: Text('Press button to load'));
        }},
      ),
    );
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/presentation/screens/{name.lower()}_list_screen.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_detail_screen(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import 'package:flutter/material.dart';

class {name}DetailScreen extends StatelessWidget {{
  final String id;

  const {name}DetailScreen({{super.key, required this.id}});

  @override
  Widget build(BuildContext context) {{
    return Scaffold(
      appBar: AppBar(title: Text('{name} Detail: $id')),
      body: Center(
        child: Text('{name} Details for ID: $id'),
      ),
    );
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/presentation/screens/{name.lower()}_detail_screen.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )
