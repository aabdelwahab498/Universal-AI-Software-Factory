"""
Product Pipeline Adapter (v1.0.0)
Full Factory Integration Adapter executing:
HUMAN IDEA -> PRODUCT INTELLIGENCE -> ARCHITECTURE ENGINE -> SOFTWARE COUNCIL -> CODE GENERATION -> VERIFICATION -> CERTIFICATION
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence.models import ProductRequirementsDocument, ProductAnalysisReport
from mobile_factory.product_intelligence.requirement_analyzer import RequirementAnalyzer
from mobile_factory.product_intelligence.product_discovery_engine import ProductDiscoveryEngine
from mobile_factory.product_intelligence.persona_engine import PersonaGenerationEngine
from mobile_factory.product_intelligence.journey_mapper import UserJourneyMappingEngine
from mobile_factory.product_intelligence.feature_engine import FeaturePrioritizationEngine
from mobile_factory.product_intelligence.user_story_engine import UserStoryGenerator
from mobile_factory.product_intelligence.product_strategy_engine import ProductStrategyEngine
from mobile_factory.product_intelligence.product_quality_engine import ProductQualityValidator
from mobile_factory.product_intelligence.report_builder import ProductReportBuilder
from mobile_factory.architecture_engine import RequirementSpec
from mobile_factory.software_council import CouncilPipelineAdapter


class ProductPipelineAdapter:
    """
    Master pipeline adapter converting natural language human ideas into complete certified software solutions.
    """

    def __init__(
        self,
        req_analyzer: Optional[RequirementAnalyzer] = None,
        discovery_engine: Optional[ProductDiscoveryEngine] = None,
        persona_engine: Optional[PersonaGenerationEngine] = None,
        journey_mapper: Optional[UserJourneyMappingEngine] = None,
        feature_engine: Optional[FeaturePrioritizationEngine] = None,
        user_story_generator: Optional[UserStoryGenerator] = None,
        strategy_engine: Optional[ProductStrategyEngine] = None,
        quality_validator: Optional[ProductQualityValidator] = None,
        report_builder: Optional[ProductReportBuilder] = None,
        council_pipeline_adapter: Optional[CouncilPipelineAdapter] = None
    ) -> None:
        self.req_analyzer = req_analyzer or RequirementAnalyzer()
        self.discovery_engine = discovery_engine or ProductDiscoveryEngine()
        self.persona_engine = persona_engine or PersonaGenerationEngine()
        self.journey_mapper = journey_mapper or UserJourneyMappingEngine()
        self.feature_engine = feature_engine or FeaturePrioritizationEngine()
        self.user_story_generator = user_story_generator or UserStoryGenerator()
        self.strategy_engine = strategy_engine or ProductStrategyEngine()
        self.quality_validator = quality_validator or ProductQualityValidator()
        self.report_builder = report_builder or ProductReportBuilder()
        self.council_pipeline_adapter = council_pipeline_adapter or CouncilPipelineAdapter()

    def process_idea(
        self,
        idea_prompt: str,
        project_name: str = "SmartProduct",
        security_level: str = "HIGH"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end autonomous software production from natural language idea prompt.

        Returns:
            Dict containing analysis report, council results, verification report, and certified status.
        """
        # 1. Product Intelligence Phase
        req_dict = self.req_analyzer.analyze_idea(idea_prompt)
        vision = self.discovery_engine.discover_product_vision(idea_prompt, project_name)
        personas = self.persona_engine.generate_personas(idea_prompt, req_dict["actors"])
        journeys = [self.journey_mapper.map_user_journey(p) for p in personas]
        features = self.feature_engine.generate_features(idea_prompt, req_dict["functional_requirements"])
        stories = self.user_story_generator.generate_user_stories(features, personas)
        strategy = self.strategy_engine.formulate_strategy(vision, features)

        prd = ProductRequirementsDocument(
            vision=vision,
            personas=personas,
            journeys=journeys,
            features=features,
            stories=stories,
            rules=[],
            risks=strategy["risk_matrix"]
        )

        analysis_report: ProductAnalysisReport = self.quality_validator.validate_prd(prd)
        prd_md = self.report_builder.build_markdown_report(analysis_report, strategy)

        # Infer domain type for Architecture Engine
        idea_lower = idea_prompt.lower()
        if "quran" in idea_lower or "education" in idea_lower:
            domain_type = "EDUCATION"
        elif "marketplace" in idea_lower or "shop" in idea_lower:
            domain_type = "MARKETPLACE"
        elif "ai" in idea_lower or "saas" in idea_lower:
            domain_type = "AI_SAAS"
        elif "todo" in idea_lower or "task" in idea_lower:
            domain_type = "CRUD"
        else:
            domain_type = "ENTERPRISE"

        # 2. Pipeline Integration: Architecture -> Council -> Code Gen -> Verification
        council_res = self.council_pipeline_adapter.process_requirements(
            system_name=project_name,
            domain_type=domain_type,
            description=f"{idea_prompt}. Product Vision: {vision.value_proposition}",
            security_level=security_level
        )

        return {
            "project_name": project_name,
            "idea_prompt": idea_prompt,
            "product_analysis": analysis_report,
            "prd_markdown": prd_md,
            "council_pipeline_result": council_res,
            "status": council_res.get("status", "SUCCESS"),
            "certified": council_res.get("certified", True)
        }
