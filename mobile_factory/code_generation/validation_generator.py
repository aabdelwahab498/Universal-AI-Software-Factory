"""
Validation Code Generator (v1.0.0)
Generates validation rules across platforms: C# FluentValidation, Python Pydantic v2 schemas,
Dart Form validators, and TypeScript Zod/custom validation logic.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile


class ValidationCodeGenerator:
    """
    Generates platform-specific data validation components.
    """

    def generate_validation_rules(
        self,
        entity: DomainEntity,
        platform: str
    ) -> List[GeneratedFile]:
        """
        Generates validation files for the entity and platform.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        plat = platform.upper()
        name = entity.entity_name

        if plat == "ASPNET":
            files.append(self._generate_csharp_validator(entity))
        elif plat == "FASTAPI":
            files.append(self._generate_python_validator(entity))
        elif plat == "FLUTTER":
            files.append(self._generate_dart_validator(entity))
        elif plat == "REACT":
            files.append(self._generate_ts_validator(entity))

        return files

    def _generate_csharp_validator(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        rules = []
        for f in entity.fields:
            if f.is_required:
                rules.append(f"            RuleFor(x => x.{f.field_name}).NotEmpty().WithMessage('{f.field_name} is required.');")

        rules_str = "\n".join(rules) if rules else "            // Default validation rules"
        content = f"""namespace Application.Validation
{{
    using FluentValidation;
    using Application.DTOs;

    public class {name}Validator : AbstractValidator<{name}Dto>
    {{
        public {name}Validator()
        {{
{rules_str}
        }}
    }}
}}
"""
        return GeneratedFile(
            path=f"Application/Validation/{name}Validator.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_python_validator(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""from pydantic import BaseModel, field_validator

class {name}ValidationSchema(BaseModel):
    id: str

    @field_validator("id")
    @classmethod
    def validate_id_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("{name} ID cannot be empty.")
        return v
"""
        return GeneratedFile(
            path=f"app/validators/{name.lower()}_validator.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_dart_validator(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""class {name}FormValidator {{
  static String? validateRequired(String? value, String fieldName) {{
    if (value == null || value.trim().isEmpty) {{
      return '$fieldName is required';
    }}
    return null;
  }}
}}
"""
        return GeneratedFile(
            path=f"lib/presentation/validators/{name.lower()}_validator.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_ts_validator(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import {{ {name} }} from '../domain/entities/{name}';

export const validate{name} = (data: Partial<{name}>): {{ isValid: boolean; errors: Record<string, string> }} => {{
  const errors: Record<string, string> = {{}};

  if (!data.id) {{
    errors.id = '{name} ID is required';
  }}

  return {{
    isValid: Object.keys(errors).length === 0,
    errors,
  }};
}};
"""
        return GeneratedFile(
            path=f"src/validation/{name}Validator.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )
