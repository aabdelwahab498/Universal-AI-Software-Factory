"""
Domain Code Generator (v1.0.0)
Generates Domain-Driven Design (DDD) artifacts: Entities, Value Objects, Aggregates,
Repository Interfaces, Use Cases, Specifications, Domain Services, Factory Classes, and Business Rules.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, DomainEntityField, GeneratedFile


class DomainCodeGenerator:
    """
    Generates DDD domain model layers for target applications.
    Implements Workstream 1: Domain Code Generation.
    """

    def generate_domain_layer(
        self,
        entity: DomainEntity,
        language: str = "csharp"
    ) -> List[GeneratedFile]:
        """
        Generates all DDD artifacts for a given domain entity.

        Args:
            entity: DomainEntity specification
            language: Target language ('csharp', 'typescript', 'python', 'dart')

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        name = entity.entity_name

        if language.lower() in ["csharp", "cs", "aspnet"]:
            files.append(self._generate_csharp_entity(entity))
            files.append(self._generate_csharp_value_object(name))
            files.append(self._generate_csharp_aggregate(entity))
            files.append(self._generate_csharp_repository_interface(name))
            files.append(self._generate_csharp_use_cases(name))
            files.append(self._generate_csharp_specification(name))
            files.append(self._generate_csharp_domain_service(name))
            files.append(self._generate_csharp_factory(entity))
            files.append(self._generate_csharp_business_rules(name))

        elif language.lower() in ["python", "fastapi"]:
            files.append(self._generate_python_entity(entity))
            files.append(self._generate_python_value_object(name))
            files.append(self._generate_python_repository_interface(name))
            files.append(self._generate_python_use_cases(name))
            files.append(self._generate_python_domain_service(name))

        elif language.lower() in ["typescript", "react"]:
            files.append(self._generate_ts_entity(entity))
            files.append(self._generate_ts_repository_interface(name))

        elif language.lower() in ["dart", "flutter"]:
            files.append(self._generate_dart_entity(entity))
            files.append(self._generate_dart_repository_interface(name))

        return files

    # ------------------------------------------------------------------
    # C# / .NET DDD Generators
    # ------------------------------------------------------------------
    def _generate_csharp_entity(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        props_code = []
        for f in entity.fields:
            cs_type = self._map_to_csharp_type(f.field_type)
            props_code.append(f"    public {cs_type} {f.field_name} {{ get; private set; }}")

        props_str = "\n".join(props_code)
        content = f"""namespace Domain.Entities
{{
    public class {name} : BaseEntity
    {{
        public Guid Id {{ get; private set; }}
{props_str}
        public DateTime CreatedAt {{ get; private set; }}
        public DateTime? UpdatedAt {{ get; private set; }}

        public {name}()
        {{
            Id = Guid.NewGuid();
            CreatedAt = DateTime.UtcNow;
        }}

        public {name}(Guid id)
        {{
            Id = id;
            CreatedAt = DateTime.UtcNow;
        }}

        public void UpdateTimestamp()
        {{
            UpdatedAt = DateTime.UtcNow;
        }}
    }}

    public abstract class BaseEntity
    {{
        private readonly List<object> _domainEvents = new();
        public IReadOnlyCollection<object> DomainEvents => _domainEvents.AsReadOnly();

        public void AddDomainEvent(object domainEvent)
        {{
            _domainEvents.Add(domainEvent);
        }}

        public void ClearDomainEvents()
        {{
            _domainEvents.Clear();
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Entities/{name}.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_value_object(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.ValueObjects
{{
    public class {entity_name}Id : ValueObject
    {{
        public Guid Value {{ get; }}

        public {entity_name}Id(Guid value)
        {{
            if (value == Guid.Empty)
                throw new ArgumentException("{entity_name}Id cannot be empty.", nameof(value));
            Value = value;
        }}

        public static {entity_name}Id New() => new {entity_name}Id(Guid.NewGuid());

        protected override IEnumerable<object> GetEqualityComponents()
        {{
            yield return Value;
        }}
    }}

    public abstract class ValueObject
    {{
        protected abstract IEnumerable<object> GetEqualityComponents();

        public override bool Equals(object? obj)
        {{
            if (obj == null || obj.GetType() != GetType()) return false;
            var other = (ValueObject)obj;
            return GetEqualityComponents().SequenceEqual(other.GetEqualityComponents());
        }}

        public override int GetHashCode()
        {{
            return GetEqualityComponents().Aggregate(0, (acc, obj) => HashCode.Combine(acc, obj));
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/ValueObjects/{entity_name}Id.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_aggregate(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Domain.Aggregates
{{
    using Domain.Entities;

    public class {name}AggregateRoot : {name}
    {{
        public int Version {{ get; private set; }} = 1;

        public {name}AggregateRoot() : base() {{ }}

        public void IncrementVersion()
        {{
            Version++;
            UpdateTimestamp();
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Aggregates/{name}AggregateRoot.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_repository_interface(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.Repositories
{{
    using Domain.Entities;

    public interface I{entity_name}Repository
    {{
        Task<{entity_name}?> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
        Task<IReadOnlyList<{entity_name}>> GetAllAsync(int page = 1, int pageSize = 10, CancellationToken cancellationToken = default);
        Task<{entity_name}> AddAsync({entity_name} entity, CancellationToken cancellationToken = default);
        Task UpdateAsync({entity_name} entity, CancellationToken cancellationToken = default);
        Task DeleteAsync(Guid id, CancellationToken cancellationToken = default);
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Repositories/I{entity_name}Repository.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_use_cases(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.UseCases
{{
    using Domain.Entities;
    using Domain.Repositories;

    public class Get{entity_name}ByIdUseCase
    {{
        private readonly I{entity_name}Repository _repository;

        public Get{entity_name}ByIdUseCase(I{entity_name}Repository repository)
        {{
            _repository = repository ?? throw new ArgumentNullException(nameof(repository));
        }}

        public async Task<{entity_name}?> ExecuteAsync(Guid id, CancellationToken cancellationToken = default)
        {{
            return await _repository.GetByIdAsync(id, cancellationToken);
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/UseCases/Get{entity_name}ByIdUseCase.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_specification(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.Specifications
{{
    using System.Linq.Expressions;
    using Domain.Entities;

    public class Active{entity_name}Specification : ISpecification<{entity_name}>
    {{
        public Expression<Func<{entity_name}, bool>> ToExpression()
        {{
            return entity => entity.Id != Guid.Empty;
        }}

        public bool IsSatisfiedBy({entity_name} entity)
        {{
            return entity.Id != Guid.Empty;
        }}
    }}

    public interface ISpecification<T>
    {{
        Expression<Func<T, bool>> ToExpression();
        bool IsSatisfiedBy(T entity);
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Specifications/Active{entity_name}Specification.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_domain_service(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.Services
{{
    using Domain.Entities;
    using Domain.Repositories;

    public class {entity_name}DomainService
    {{
        private readonly I{entity_name}Repository _repository;

        public {entity_name}DomainService(I{entity_name}Repository repository)
        {{
            _repository = repository;
        }}

        public async Task<bool> ValidateAndRegisterAsync({entity_name} entity)
        {{
            var existing = await _repository.GetByIdAsync(entity.Id);
            if (existing != null)
                return false;

            await _repository.AddAsync(entity);
            return true;
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Services/{entity_name}DomainService.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_factory(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""namespace Domain.Factories
{{
    using Domain.Entities;

    public static class {name}Factory
    {{
        public static {name} CreateNew()
        {{
            return new {name}();
        }}

        public static {name} CreateWithId(Guid id)
        {{
            return new {name}(id);
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Factories/{name}Factory.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_csharp_business_rules(self, entity_name: str) -> GeneratedFile:
        content = f"""namespace Domain.Rules
{{
    using Domain.Entities;

    public static class {entity_name}BusinessRules
    {{
        public static bool EnsureValidId({entity_name} entity)
        {{
            return entity.Id != Guid.Empty;
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Domain/Rules/{entity_name}BusinessRules.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    # ------------------------------------------------------------------
    # Python DDD Generators
    # ------------------------------------------------------------------
    def _generate_python_entity(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        field_defs = []
        for f in entity.fields:
            if f.field_name.lower() == "id":
                continue
            py_type = self._map_to_python_type(f.field_type)
            field_defs.append(f"    {f.field_name.lower()}: {py_type}")

        fields_str = "\n".join(field_defs) if field_defs else "    pass"
        content = f"""from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid

@dataclass
class {name}:
{fields_str}
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime | None = None

    def update_timestamp(self) -> None:
        self.updated_at = datetime.now(timezone.utc)
"""
        return GeneratedFile(
            path=f"app/domain/entities/{name.lower()}.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_python_value_object(self, entity_name: str) -> GeneratedFile:
        content = f"""from dataclasses import dataclass

@dataclass(frozen=True)
class {entity_name}Id:
    value: str

    def __post_init__(self):
        if not self.value:
            raise ValueError("{entity_name}Id value cannot be empty.")
"""
        return GeneratedFile(
            path=f"app/domain/value_objects/{entity_name.lower()}_id.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_python_repository_interface(self, entity_name: str) -> GeneratedFile:
        content = f"""from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.{entity_name.lower()} import {entity_name}

class I{entity_name}Repository(ABC):

    @abstractmethod
    async def get_by_id(self, item_id: str) -> Optional[{entity_name}]:
        pass

    @abstractmethod
    async def list_all(self, page: int = 1, page_size: int = 10) -> List[{entity_name}]:
        pass

    @abstractmethod
    async def create(self, entity: {entity_name}) -> {entity_name}:
        pass

    @abstractmethod
    async def update(self, entity: {entity_name}) -> {entity_name}:
        pass

    @abstractmethod
    async def delete(self, item_id: str) -> bool:
        pass
"""
        return GeneratedFile(
            path=f"app/domain/repositories/i_{entity_name.lower()}_repository.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_python_use_cases(self, entity_name: str) -> GeneratedFile:
        content = f"""from typing import Optional
from app.domain.entities.{entity_name.lower()} import {entity_name}
from app.domain.repositories.i_{entity_name.lower()}_repository import I{entity_name}Repository

class Get{entity_name}ByIdUseCase:
    def __init__(self, repository: I{entity_name}Repository):
        self.repository = repository

    async def execute(self, item_id: str) -> Optional[{entity_name}]:
        return await self.repository.get_by_id(item_id)
"""
        return GeneratedFile(
            path=f"app/domain/use_cases/get_{entity_name.lower()}_by_id.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_python_domain_service(self, entity_name: str) -> GeneratedFile:
        content = f"""from app.domain.entities.{entity_name.lower()} import {entity_name}
from app.domain.repositories.i_{entity_name.lower()}_repository import I{entity_name}Repository

class {entity_name}DomainService:
    def __init__(self, repository: I{entity_name}Repository):
        self.repository = repository

    async def register(self, entity: {entity_name}) -> {entity_name}:
        existing = await self.repository.get_by_id(entity.id)
        if existing:
            raise ValueError(f"{entity_name} with ID {{entity.id}} already exists.")
        return await self.repository.create(entity)
"""
        return GeneratedFile(
            path=f"app/domain/services/{entity_name.lower()}_service.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    # ------------------------------------------------------------------
    # TypeScript DDD Generators
    # ------------------------------------------------------------------
    def _generate_ts_entity(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        field_defs = []
        for f in entity.fields:
            ts_type = self._map_to_ts_type(f.field_type)
            req = "" if f.is_required else "?"
            field_defs.append(f"  {f.field_name}{req}: {ts_type};")

        fields_str = "\n".join(field_defs)
        content = f"""export interface {name} {{
  id: string;
{fields_str}
  createdAt: string;
  updatedAt?: string;
}}
"""
        return GeneratedFile(
            path=f"src/domain/entities/{name}.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_ts_repository_interface(self, entity_name: str) -> GeneratedFile:
        content = f"""import {{ {entity_name} }} from '../entities/{entity_name}';

export interface I{entity_name}Repository {{
  getById(id: string): Promise<{entity_name} | null>;
  getAll(page?: number, pageSize?: number): Promise<{entity_name}[]>;
  create(entity: Omit<{entity_name}, 'id' | 'createdAt'>): Promise<{entity_name}>;
  update(id: string, entity: Partial<{entity_name}>): Promise<{entity_name}>;
  delete(id: string): Promise<boolean>;
}}
"""
        return GeneratedFile(
            path=f"src/domain/repositories/I{entity_name}Repository.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    # ------------------------------------------------------------------
    # Dart DDD Generators
    # ------------------------------------------------------------------
    def _generate_dart_entity(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        field_defs = []
        constructor_params = []
        for f in entity.fields:
            dart_type = self._map_to_dart_type(f.field_type)
            field_defs.append(f"  final {dart_type} {f.field_name.lower()};")
            constructor_params.append(f"    required this.{f.field_name.lower()},")

        fields_str = "\n".join(field_defs)
        ctor_str = "\n".join(constructor_params)
        content = f"""class {name}Entity {{
  final String id;
{fields_str}
  final DateTime createdAt;

  const {name}Entity({{
    required this.id,
{ctor_str}
    required this.createdAt,
  }});
}}
"""
        return GeneratedFile(
            path=f"lib/domain/entities/{name.lower()}_entity.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_dart_repository_interface(self, entity_name: str) -> GeneratedFile:
        content = f"""import '../entities/{entity_name.lower()}_entity.dart';

abstract class {entity_name}Repository {{
  Future<{entity_name}Entity?> getById(String id);
  Future<List<{entity_name}Entity>> getAll({{int page = 1, int pageSize = 10}});
  Future<{entity_name}Entity> create({entity_name}Entity entity);
  Future<void> update({entity_name}Entity entity);
  Future<void> delete(String id);
}}
"""
        return GeneratedFile(
            path=f"lib/domain/repositories/{entity_name.lower()}_repository.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    # ------------------------------------------------------------------
    # Type Mappers
    # ------------------------------------------------------------------
    def _map_to_csharp_type(self, type_str: str) -> str:
        t = type_str.lower()
        if t in ["string", "str", "text"]: return "string"
        if t in ["int", "integer", "number"]: return "int"
        if t in ["double", "float", "decimal"]: return "decimal"
        if t in ["bool", "boolean"]: return "bool"
        if t in ["datetime", "date"]: return "DateTime"
        if t in ["uuid", "guid"]: return "Guid"
        return "string"

    def _map_to_python_type(self, type_str: str) -> str:
        t = type_str.lower()
        if t in ["string", "str", "text"]: return "str"
        if t in ["int", "integer", "number"]: return "int"
        if t in ["double", "float", "decimal"]: return "float"
        if t in ["bool", "boolean"]: return "bool"
        if t in ["datetime", "date"]: return "datetime"
        return "str"

    def _map_to_ts_type(self, type_str: str) -> str:
        t = type_str.lower()
        if t in ["string", "str", "text", "uuid", "guid"]: return "string"
        if t in ["int", "integer", "number", "double", "float", "decimal"]: return "number"
        if t in ["bool", "boolean"]: return "boolean"
        if t in ["datetime", "date"]: return "string"
        return "string"

    def _map_to_dart_type(self, type_str: str) -> str:
        t = type_str.lower()
        if t in ["string", "str", "text", "uuid", "guid"]: return "String"
        if t in ["int", "integer"]: return "int"
        if t in ["double", "float", "number", "decimal"]: return "double"
        if t in ["bool", "boolean"]: return "bool"
        if t in ["datetime", "date"]: return "DateTime"
        return "String"
