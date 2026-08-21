from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class DependencyScanReport:
    package_file: str
    vulnerable_packages: List[str] = field(default_factory=list)
    outdated_packages: List[str] = field(default_factory=list)
    license_risks: List[str] = field(default_factory=list)

class DependencyScanner:
    """
    Analyzes project dependencies (requirements.txt, package.json), detecting vulnerabilities and license risks.
    """
    KNOWN_VULNERABLE = {"requests": "2.18.0", "pyyaml": "5.3.0", "express": "4.15.0"}
    GPL_LICENSES = ["gpl-3.0", "agpl-3.0"]

    def scan_dependencies(self, manifest_content: str, file_name: str = "requirements.txt") -> DependencyScanReport:
        vulns = []
        outdated = []
        licenses = []

        lines = manifest_content.splitlines()
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            for pkg, bad_ver in self.KNOWN_VULNERABLE.items():
                if pkg in line.lower() and bad_ver in line:
                    vulns.append(f"Vulnerable package version: {line}")

            if "gpl" in line.lower():
                licenses.append(f"Copyleft License Alert: {line}")

        return DependencyScanReport(
            package_file=file_name,
            vulnerable_packages=vulns,
            outdated_packages=outdated,
            license_risks=licenses
        )
