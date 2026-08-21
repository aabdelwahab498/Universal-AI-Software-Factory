"""
Mobile Factory Contracts Module.
Exposes abstract base classes (ABC) for all Mobile Factory service layers.
"""

from __future__ import annotations

from mobile_factory.contracts.analyzer_contract import IMobileProjectAnalyzer
from mobile_factory.contracts.parser_contract import IDartParser
from mobile_factory.contracts.detector_contracts import IFlutterArchitectureDetector, IStateManagementDetector
from mobile_factory.contracts.generator_contract import IMobileCodeGenerator
from mobile_factory.contracts.validator_contract import IMobileValidator
from mobile_factory.contracts.agent_contract import IMobileAgent
from mobile_factory.contracts.deployment_contract import IMobileDeploymentProvider

__all__ = [
    "IMobileProjectAnalyzer",
    "IDartParser",
    "IFlutterArchitectureDetector",
    "IStateManagementDetector",
    "IMobileCodeGenerator",
    "IMobileValidator",
    "IMobileAgent",
    "IMobileDeploymentProvider",
]
