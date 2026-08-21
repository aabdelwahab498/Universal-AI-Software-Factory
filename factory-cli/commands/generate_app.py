"""
Factory CLI generate-app Subcommand (v1.0.0)
Triggers full-stack application code generation from a project specification JSON file
via MasterApplicationFactory.
"""

from __future__ import annotations
import json
import os
import sys
from typing import Optional

from orchestration.master_factory import MasterApplicationFactory


def execute_generate_app(spec_path: str, output_dir: Optional[str] = None) -> int:
    """
    Executes full-stack application generation CLI command.

    Returns:
        0 on success, 1 on failure.
    """
    print(f"Loading project specification from '{spec_path}'...")
    factory = MasterApplicationFactory()

    try:
        result = factory.generate_from_file(spec_path, output_dir=output_dir)
        print("==================================================")
        print(f"Master Application Generation State: {result.state.value}")
        print(f"Project Name:     {result.project_name}")
        print(f"Verified Targets: {', '.join(result.verified_targets)}")
        print(f"Artifact Count:   {result.artifact_manifest.get('artifact_count', 0)}")
        print(f"Total Line Count: {result.artifact_manifest.get('total_line_count', 0)}")
        print(f"Duration:         {result.duration_seconds}s")

        if result.errors:
            print("Errors Encountered:")
            for err in result.errors:
                print(f"  - [{err.get('error_category', 'UNKNOWN')}] {err.get('message', '')}")
            print("==================================================")
            return 1

        print("==================================================")
        return 0

    except Exception as e:
        print("==================================================")
        print(f"Generation Failed: {e}")
        print("==================================================")
        return 1
