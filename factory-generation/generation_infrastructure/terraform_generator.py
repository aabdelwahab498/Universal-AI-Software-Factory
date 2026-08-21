"""
Terraform IaC Generator (v0.19.0)
Generates Terraform IaC HCL modules for cloud infrastructure provisioning.
"""

from typing import Dict, Any, List, Optional


class TerraformIaCGenerator:
    """
    Generates Terraform HCL infrastructure modules.
    """

    def generate_terraform_main(self, cloud_provider: str = "aws") -> str:
        """Generates main.tf file string."""
        cp = cloud_provider.lower()
        if cp == "aws":
            return """provider "aws" {
  region = "us-east-1"
}

resource "aws_s3_bucket" "app_storage" {
  bucket = "generated-app-storage-bucket"
}
"""
        else:
            return """provider "google" {
  project = "generated-gcp-project"
  region  = "us-central1"
}
"""
