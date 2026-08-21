import hashlib
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .plugin_manifest import PluginManifest

@dataclass
class MarketplacePackage:
    manifest: PluginManifest
    publisher: str = "Verified Publisher"
    category: str = "General"
    rating: float = 5.0
    downloads: int = 100
    digital_signature: str = "SIG_RSA_SHA256_MOCK"
    verified: bool = True

class PluginMarketplace:
    """
    Marketplace Backend Foundation Engine.
    Handles searching, package metadata indexing, publisher verification, categories, ratings,
    and digital signature verification.
    """
    def __init__(self):
        self._packages: Dict[str, MarketplacePackage] = {}
        self._init_default_marketplace()

    def _init_default_marketplace(self):
        # Register a set of standard marketplace packages
        code_analyzer = PluginManifest(
            id="code_analyzer",
            name="Code Analyzer Plugin",
            version="1.0.0",
            author="Factory Team",
            description="Performs deep static code analysis and linting.",
            tags=["analysis", "qa", "code-quality"]
        )
        self.register_package(MarketplacePackage(manifest=code_analyzer, category="Code Quality", rating=4.9))

        security_auditor = PluginManifest(
            id="security_auditor",
            name="Security Auditor Plugin",
            version="1.2.0",
            author="Security Lab",
            description="Scans dependencies and codebase for vulnerabilities.",
            tags=["security", "audit", "compliance"]
        )
        self.register_package(MarketplacePackage(manifest=security_auditor, category="Security", rating=5.0))

    def register_package(self, package: MarketplacePackage) -> None:
        self._packages[package.manifest.id] = package

    def search(self, query: str = "", category: Optional[str] = None) -> List[MarketplacePackage]:
        results = []
        q_lower = query.lower()
        for pkg in self._packages.values():
            if category and pkg.category.lower() != category.lower():
                continue
            if not query or q_lower in pkg.manifest.name.lower() or q_lower in pkg.manifest.description.lower() or any(q_lower in t.lower() for t in pkg.manifest.tags):
                results.append(pkg)
        return results

    def get_package(self, plugin_id: str) -> Optional[MarketplacePackage]:
        return self._packages.get(plugin_id)

    def verify_digital_signature(self, plugin_id: str) -> bool:
        pkg = self.get_package(plugin_id)
        if not pkg:
            return False
        # Placeholder verification algorithm
        return pkg.verified and bool(pkg.digital_signature)

    def rate_package(self, plugin_id: str, rating: float) -> float:
        pkg = self.get_package(plugin_id)
        if pkg:
            pkg.rating = round((pkg.rating + rating) / 2.0, 2)
            return pkg.rating
        return 0.0
