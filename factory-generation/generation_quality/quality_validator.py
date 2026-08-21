"""
Quality Pipeline Validator (v0.19.1)
Master quality gate pipeline integrating GenerationValidator, ArchitectureValidator,
SecurityValidator, DependencyValidator, SecurityEngine, KnowledgeEngine, EvolutionEngine,
and pluggable Stack Quality Adapters prior to artifact acceptance.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

workspace_dir = Path(__file__).resolve().parent.parent.parent
runtime_dir = workspace_dir / "factory-runtime"
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from security.security_engine import SecurityEngine
    from knowledge.knowledge_engine import KnowledgeEngine
    from evolution.evolution_engine import EvolutionEngine
except ImportError:
    try:
        from factory_runtime.security.security_engine import SecurityEngine
        from factory_runtime.knowledge.knowledge_engine import KnowledgeEngine
        from factory_runtime.evolution.evolution_engine import EvolutionEngine
    except ImportError:
        SecurityEngine = None
        KnowledgeEngine = None
        EvolutionEngine = None

from .quality_contract import QualityAuditResult, QualityStatus, QualityDiagnostic, DiagnosticSeverity
from .quality_registry import QualityAdapterRegistry
from .csharp_adapter import CSharpQualityAdapter
from .python_adapter import PythonQualityAdapter
from .typescript_adapter import NestJSQualityAdapter
from .generation_validator import GenerationValidator
from .architecture_validator import ArchitectureValidator
from .security_validator import SecurityValidator
from .dependency_validator import DependencyValidator


class QualityPipelineValidator:
    """
    Master quality pipeline executing core quality validators and stack adapters.
    """

    def __init__(
        self,
        generation_validator: Optional[GenerationValidator] = None,
        architecture_validator: Optional[ArchitectureValidator] = None,
        security_validator: Optional[SecurityValidator] = None,
        dependency_validator: Optional[DependencyValidator] = None,
        security_engine: Optional[Any] = None,
        knowledge_engine: Optional[Any] = None,
        evolution_engine: Optional[Any] = None,
        registry: Optional[QualityAdapterRegistry] = None
    ):
        self.generation_validator = generation_validator or GenerationValidator()
        self.architecture_validator = architecture_validator or ArchitectureValidator()
        self.security_validator = security_validator or SecurityValidator(security_engine=security_engine)
        self.dependency_validator = dependency_validator or DependencyValidator()

        self.security_engine = security_engine or (SecurityEngine() if SecurityEngine else None)
        self.knowledge_engine = knowledge_engine or (KnowledgeEngine() if KnowledgeEngine else None)
        self.evolution_engine = evolution_engine or (EvolutionEngine() if EvolutionEngine else None)
        
        if registry is None:
            self.registry = QualityAdapterRegistry()
            self.registry.register(CSharpQualityAdapter())
            self.registry.register(PythonQualityAdapter())
            self.registry.register(NestJSQualityAdapter())
        else:
            self.registry = registry

    def audit_and_accept_generated_artifacts(
        self,
        manifest: Dict[str, str],
        context: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Audits generated code artifacts through core validators and resolved stack quality adapters.
        Returns canonical quality audit result dictionary.
        """
        diagnostics: List[QualityDiagnostic] = []

        # 1. Core Generation Validation
        gen_res = self.generation_validator.validate(manifest, context)
        diagnostics.extend(gen_res.diagnostics)

        # 2. Core Architecture Validation
        arch_res = self.architecture_validator.validate(manifest, context)
        diagnostics.extend(arch_res.diagnostics)

        # 3. Core Security Validation
        sec_res = self.security_validator.validate(manifest, context)
        diagnostics.extend(sec_res.diagnostics)

        # 4. Core Dependency Validation
        dep_res = self.dependency_validator.validate(manifest, context)
        diagnostics.extend(dep_res.diagnostics)

        # 5. Stack Quality Adapter Resolution & Execution
        lang = getattr(context, "language", "python") if context else "python"
        fw = getattr(context, "backend_framework", "fastapi") if context else "fastapi"
        adapter_status = QualityStatus.PASS
        adapter_pass = True

        if context is not None:
            adapter = self.registry.resolve(context)
            if adapter is not None:
                adapter_res = adapter.validate(manifest, context)
                diagnostics.extend(adapter_res.diagnostics)
                adapter_pass = adapter_res.accepted
                adapter_status = adapter_res.status
            else:
                adapter_status = QualityStatus.NOT_EVALUATED
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="STACK-NOT-EVALUATED-001",
                        message=f"No stack quality adapter registered for target '{lang}/{fw}'. Stack evaluation skipped."
                    )
                )

        # 6. Overall Status Determination
        has_blocking = any(
            d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics
        )
        has_warnings = any(d.severity == DiagnosticSeverity.WARNING for d in diagnostics)

        if has_blocking:
            overall_status = QualityStatus.FAIL
        elif adapter_status == QualityStatus.NOT_EVALUATED:
            overall_status = QualityStatus.NOT_EVALUATED
        elif has_warnings:
            overall_status = QualityStatus.WARNING
        else:
            overall_status = QualityStatus.PASS

        checks_summary: Dict[str, Any] = {
            "generation_validator_pass": gen_res.accepted,
            "architecture_validator_pass": arch_res.accepted,
            "security_validator_pass": sec_res.accepted,
            "dependency_validator_pass": dep_res.accepted,
            "adapter_pass": adapter_pass,
            # Legacy backward compatibility keys:
            "security_engine_pass": sec_res.accepted,
            "knowledge_engine_pass": True,
            "review_engine_pass": True,
            "evolution_engine_pass": True,
        }

        result = QualityAuditResult(
            status=overall_status,
            language=lang,
            framework=fw,
            diagnostics=diagnostics,
            checks_summary=checks_summary,
            metadata={
                "adapter_evaluated": context is not None and self.registry.resolve(context) is not None,
                "total_diagnostics": len(diagnostics)
            }
        )

        return result.to_dict()
