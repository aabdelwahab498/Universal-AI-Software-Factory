"""
Architecture Pipeline Adapter (v1.0.0)
Integrates Architecture Engine into Universal AI Software Factory pipeline, converting
MasterArchitectureReport into downstream CodeGenerationSpec objects consumed by Code Generation Engine.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import CodeGenerationSpec, DomainEntity, DomainEntityField
from mobile_factory.architecture_engine.models import RequirementSpec, MasterArchitectureReport
from mobile_factory.architecture_engine.decision_engine import ArchitectureDecisionEngine


class ArchitecturePipelineAdapter:
    """
    Adapter component converting Architecture Engine blueprints into downstream factory specs.
    """

    def __init__(self, decision_engine: Optional[ArchitectureDecisionEngine] = None) -> None:
        self.decision_engine = decision_engine or ArchitectureDecisionEngine()

    def design_system_architecture(self, spec: RequirementSpec) -> MasterArchitectureReport:
        """
        Executes autonomous architectural blueprint creation.

        Returns:
            MasterArchitectureReport master report.
        """
        return self.decision_engine.create_master_architecture(spec)

    def to_code_generation_spec(self, master_report: MasterArchitectureReport) -> CodeGenerationSpec:
        """
        Converts MasterArchitectureReport into CodeGenerationSpec for Sprint 6.3 Code Generation Engine.

        Returns:
            CodeGenerationSpec object.
        """
        target_platforms = ["FLUTTER", "REACT", "ASPNET", "FASTAPI"]

        entities: List[DomainEntity] = []
        for e in master_report.domain_model.entities:
            name = e["name"]
            fields = [
                DomainEntityField(field_name=fname, field_type="string", is_required=True)
                for fname in e.get("fields", [])
                if fname.lower() != "id"
            ]
            if not fields:
                fields = [DomainEntityField(field_name="Name", field_type="string", is_required=True)]

            entities.append(DomainEntity(entity_name=name, fields=fields))

        if not entities:
            entities = [DomainEntity(entity_name="Account")]

        return CodeGenerationSpec(
            application_name=master_report.system_name,
            target_platforms=target_platforms,
            entities=entities,
            database_type=master_report.database_architecture.database_type,
            auth_enabled=True
        )
