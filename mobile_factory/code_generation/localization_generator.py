"""
Localization Code Generator (v1.0.0)
Generates multi-language translation files (.arb, json, i18n dictionaries) and localization providers
for Flutter and React applications.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile


class LocalizationCodeGenerator:
    """
    Generates localization resources and translation files.
    """

    def generate_localization_files(
        self,
        project_name: str,
        entities: List[DomainEntity],
        platform: str
    ) -> List[GeneratedFile]:
        """
        Generates localization assets for target platform.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        plat = platform.upper()

        if plat == "FLUTTER":
            files.append(self._generate_flutter_arb_en(project_name, entities))
            files.append(self._generate_flutter_arb_es(project_name, entities))
        elif plat == "REACT":
            files.append(self._generate_react_i18n_en(project_name, entities))
            files.append(self._generate_react_i18n_es(project_name, entities))

        return files

    def _generate_flutter_arb_en(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        entity_keys = []
        for e in entities:
            name = e.entity_name
            entity_keys.append(f'  "{name.lower()}_title": "{name} Management"')

        keys_str = ",\n".join(entity_keys)
        sep = ",\n" if entity_keys else ""

        content = f"""{{
  "@@locale": "en",
  "appTitle": "{project_name}"{sep}
{keys_str}
}}
"""
        return GeneratedFile(
            path="lib/l10n/app_en.arb",
            content=content.strip(),
            file_type="CONFIG",
            platform="FLUTTER"
        )

    def _generate_flutter_arb_es(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        entity_keys = []
        for e in entities:
            name = e.entity_name
            entity_keys.append(f'  "{name.lower()}_title": "Gestión de {name}"')

        keys_str = ",\n".join(entity_keys)
        sep = ",\n" if entity_keys else ""

        content = f"""{{
  "@@locale": "es",
  "appTitle": "{project_name}"{sep}
{keys_str}
}}
"""
        return GeneratedFile(
            path="lib/l10n/app_es.arb",
            content=content.strip(),
            file_type="CONFIG",
            platform="FLUTTER"
        )

    def _generate_react_i18n_en(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        content = f"""export const en = {{
  appTitle: '{project_name}',
  common: {{
    loading: 'Loading...',
    error: 'An error occurred',
    save: 'Save',
    cancel: 'Cancel',
  }},
}};
"""
        return GeneratedFile(
            path="src/locales/en.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_react_i18n_es(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        content = f"""export const es = {{
  appTitle: '{project_name}',
  common: {{
    loading: 'Cargando...',
    error: 'Ocurrió un error',
    save: 'Guardar',
    cancel: 'Cancelar',
  }},
}};
"""
        return GeneratedFile(
            path="src/locales/es.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )
