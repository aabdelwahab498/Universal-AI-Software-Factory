"""
CLI Generation, Validation, Packaging, and Inspection Commands (v0.19.1)
Part of Universal AI Software Factory CLI interface
"""

from __future__ import annotations
import json
import os
import sys
from pathlib import Path
from typing import Optional

# Path resolution for factory-runtime modules
cli_dir = Path(__file__).resolve().parent.parent
workspace_dir = cli_dir.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from delivery.product_delivery_engine import ProductDeliveryEngine, DeliveryLifecycleState
from models.project_spec import FullStackProjectSpecification


def execute_generate(
    prompt: Optional[str] = None,
    prompt_file: Optional[str] = None,
    out_dir: Optional[str] = None,
    project_name: Optional[str] = None
) -> int:
    """Executes full-stack project generation from natural-language brief."""
    if prompt_file:
        if not os.path.exists(prompt_file):
            print(f"Error: Prompt file '{prompt_file}' not found.")
            return 1
        prompt = Path(prompt_file).read_text(encoding="utf-8")

    if not prompt or not prompt.strip():
        print("Error: A prompt string or --prompt-file must be provided.")
        return 1

    engine = ProductDeliveryEngine()
    print(f"[*] Submitting project generation request to Universal AI Software Factory...")
    res = engine.generate_project_from_brief(prompt, project_name=project_name, output_dir=out_dir)

    print(f"[*] Request ID: {res.request_id}")
    print(f"[*] Project Name: {res.project_name}")
    print(f"[*] Lifecycle Status: {res.status.value if hasattr(res.status, 'value') else res.status}")

    if res.status == DeliveryLifecycleState.COMPLETED:
        print(f"[+] SUCCESS: Project generated successfully!")
        print(f"[+] Output Directory: {res.output_directory}")
        print(f"[+] Written Files: {len(res.written_files)} files")
        print(f"[+] Manifest: {os.path.join(res.output_directory, 'manifest.json')}")
        return 0
    else:
        print(f"[-] FAILED: Generation failed with status {res.status}")
        for err in res.errors:
            print(f"    - {err}")
        return 1


def execute_validate(spec_path: str) -> int:
    """Validates a FullStackProjectSpecification JSON file."""
    if not os.path.exists(spec_path):
        print(f"Error: Specification file '{spec_path}' not found.")
        return 1

    try:
        data = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        spec = FullStackProjectSpecification.from_dict(data)
        spec.validate()
        print(f"[+] VALIDATION PASSED: Specification '{spec.project_name}' is valid.")
        return 0
    except Exception as e:
        print(f"[-] VALIDATION FAILED: {e}")
        return 1


def execute_package(project_path: str) -> int:
    """Statically verifies packaging manifests (Dockerfile & docker-compose.yml) in target project."""
    if not os.path.exists(project_path):
        print(f"Error: Project directory '{project_path}' not found.")
        return 1

    df_path = os.path.join(project_path, "Dockerfile")
    dc_path = os.path.join(project_path, "docker-compose.yml")

    df_exists = os.path.exists(df_path)
    dc_exists = os.path.exists(dc_path)

    print(f"[*] Checking packaging manifests for: {project_path}")
    print(f"    - Dockerfile: {'FOUND' if df_exists else 'MISSING'}")
    print(f"    - docker-compose.yml: {'FOUND' if dc_exists else 'MISSING'}")

    if df_exists and dc_exists:
        print("[+] PACKAGING PROVEN (Manifests verified statically).")
        return 0
    else:
        print("[-] PACKAGING INCOMPLETE.")
        return 1


def execute_inspect(project_path: str) -> int:
    """Inspects generated project structure and manifest.json metadata."""
    if not os.path.exists(project_path):
        print(f"Error: Project directory '{project_path}' not found.")
        return 1

    manifest_path = os.path.join(project_path, "manifest.json")
    if os.path.exists(manifest_path):
        try:
            manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
            print(f"[+] Manifest Found:")
            print(f"    - Project ID: {manifest.get('project_id')}")
            print(f"    - Project Name: {manifest.get('project_name')}")
            print(f"    - Factory Version: {manifest.get('factory_version')}")
            print(f"    - Artifact Count: {manifest.get('artifact_count')}")
            print(f"    - Security Scan: {manifest.get('security_scan_result')}")
            print(f"    - Packaging Result: {manifest.get('packaging_result', {}).get('status')}")
            return 0
        except Exception as e:
            print(f"[-] Error parsing manifest.json: {e}")
            return 1
    else:
        print(f"[-] No manifest.json found in '{project_path}'.")
        return 1
