"""
Cloud Run Generator (v0.19.0)
Generates Google Cloud Run and AWS Lambda serverless deployment specifications.
"""

from typing import Dict, Any, List, Optional


class CloudRunGenerator:
    """
    Generates Cloud Run deployment specs.
    """

    def generate_cloud_run_spec(self, app_name: str = "generated-app") -> Dict[str, Any]:
        """Generates Cloud Run service specification."""
        return {
            "apiVersion": "serving.knative.dev/v1",
            "kind": "Service",
            "metadata": {"name": app_name},
            "spec": {
                "template": {
                    "spec": {
                        "containers": [{"image": f"gcr.io/project/{app_name}:latest"}]
                    }
                }
            }
        }
