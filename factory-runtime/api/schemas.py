# factory-runtime/api/schemas.py
"""API Data Transfer Objects (DTOs) for Factory Control Plane REST Endpoints."""

from __future__ import annotations
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

try:
    from pydantic import BaseModel, Field

    class ProjectCreateSchema(BaseModel):
        name: str
        project_id: Optional[str] = None
        description: Optional[str] = None
        requirements: Optional[str] = None
        vision: Optional[str] = None
        domain: Optional[str] = None

    class ProjectGenerateSchema(BaseModel):
        prompt: str
        project_name: Optional[str] = None
        output_dir: Optional[str] = None

    class ProjectResponseSchema(BaseModel):
        project_id: str
        name: str
        description: str
        status: str
        created_at: float

    class ExecutionRequestSchema(BaseModel):
        agent_names: Optional[List[str]] = None
        parameters: Optional[Dict[str, Any]] = None

    class ApprovalDecisionSchema(BaseModel):
        approved: bool
        approver: str = "Founder"
        feedback_notes: Optional[str] = None
        tenant_id: Optional[str] = None

    # Backward compatibility aliases for v0.20.4
    CreateProjectRequest = ProjectCreateSchema
    ProjectResponse = ProjectResponseSchema
    ExecutionRequest = ExecutionRequestSchema
    ExecuteProjectResponse = ProjectResponseSchema
    ExecutionResponse = BaseModel
    AgentRunResponse = BaseModel
    AgentWorkerInfo = BaseModel
    HealthCheckResponse = BaseModel

except ImportError:
    @dataclass
    class ProjectCreateSchema:
        name: str
        project_id: Optional[str] = None
        description: Optional[str] = None
        requirements: Optional[str] = None
        vision: Optional[str] = None
        domain: Optional[str] = None

    @dataclass
    class ProjectResponseSchema:
        project_id: str
        name: str
        description: str
        status: str
        created_at: float

    @dataclass
    class ExecutionRequestSchema:
        agent_names: Optional[List[str]] = None
        parameters: Optional[Dict[str, Any]] = None

    @dataclass
    class ApprovalDecisionSchema:
        approved: bool
        approver: str = "Founder"
        feedback_notes: Optional[str] = None
        tenant_id: Optional[str] = None

    CreateProjectRequest = ProjectCreateSchema
    ProjectResponse = ProjectResponseSchema
    ExecutionRequest = ExecutionRequestSchema
    ExecuteProjectResponse = ProjectResponseSchema
    ExecutionResponse = ProjectResponseSchema
    AgentRunResponse = ProjectResponseSchema
    AgentWorkerInfo = ProjectResponseSchema
    HealthCheckResponse = ProjectResponseSchema


