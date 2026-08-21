"""
API Contract Generation Engine (v1.0.0)
Analyzes entities and constructs APIContract instances, endpoints, and DTO definitions.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import APIContract, ServiceEndpoint


class APIContractGenerator:
    """Contract generator constructing REST endpoints and DTO definitions across entities."""

    def generate_contracts(self, entities: List[str]) -> List[APIContract]:
        """
        Generates APIContract list for specified domain entities.

        Returns:
            List of APIContract objects containing REST endpoints.
        """
        contracts: List[APIContract] = []

        # 1. Auth Contract
        auth_contract = APIContract(
            entity_name="Auth",
            base_path="/api/v1/auth",
            endpoints=[
                ServiceEndpoint(
                    path="/api/v1/auth/login",
                    http_method="POST",
                    request_dto="LoginRequestDto",
                    response_dto="AuthTokenResponseDto",
                    auth_required=False,
                    description="Authenticates user credentials and returns JWT token."
                ),
                ServiceEndpoint(
                    path="/api/v1/auth/register",
                    http_method="POST",
                    request_dto="RegisterUserRequestDto",
                    response_dto="UserResponseDto",
                    auth_required=False,
                    description="Registers a new user account."
                )
            ]
        )
        contracts.append(auth_contract)

        # 2. Entity Contracts
        for entity in entities:
            base = f"/api/v1/{entity.lower()}s"
            contract = APIContract(
                entity_name=entity,
                base_path=base,
                endpoints=[
                    ServiceEndpoint(
                        path=base,
                        http_method="GET",
                        request_dto="",
                        response_dto=f"List<{entity}Dto>",
                        auth_required=True,
                        description=f"Fetches list of {entity} records."
                    ),
                    ServiceEndpoint(
                        path=f"{base}/{{id}}",
                        http_method="GET",
                        request_dto="",
                        response_dto=f"{entity}Dto",
                        auth_required=True,
                        description=f"Fetches a single {entity} record by ID."
                    ),
                    ServiceEndpoint(
                        path=base,
                        http_method="POST",
                        request_dto=f"Create{entity}RequestDto",
                        response_dto=f"{entity}Dto",
                        auth_required=True,
                        description=f"Creates a new {entity} record."
                    ),
                    ServiceEndpoint(
                        path=f"{base}/{{id}}",
                        http_method="DELETE",
                        request_dto="",
                        response_dto="bool",
                        auth_required=True,
                        description=f"Deletes a {entity} record by ID."
                    )
                ]
            )
            contracts.append(contract)

        return contracts
