"""
FastAPI Code Generator (v1.0.0)
Generates complete Python FastAPI applications with AI Agent extensions.
Extends PythonBackendGenerator from factory_python.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator
from factory_python.python_generator import PythonBackendGenerator


class FastAPICodeGenerator:
    """
    Generates production-grade FastAPI microservices with AI agent services.
    Composes PythonBackendGenerator for generic Python backend capabilities
    and appends AI-specific extension capabilities.
    """

    def __init__(self, domain_gen: Optional[DomainCodeGenerator] = None) -> None:
        self.domain_gen = domain_gen or DomainCodeGenerator()
        self.python_gen = PythonBackendGenerator(domain_gen=self.domain_gen)

    def generate_fastapi_project(
        self,
        project_name: str,
        entities: List[DomainEntity],
        auth_enabled: bool = True
    ) -> List[GeneratedFile]:
        """
        Generates full FastAPI application files including AI extensions.

        Returns:
            List of GeneratedFile objects.
        """
        # Generate base generic FastAPI project with enable_ai=True for app/main.py router registration
        files = self.python_gen.generate_fastapi_project(
            project_name=project_name,
            entities=entities,
            auth_enabled=auth_enabled,
            enable_ai=True
        )

        # Append AI-specific extensions
        files.append(self._generate_ai_agent_router())
        files.append(self._generate_prompt_registry())

        return files

    def _generate_main_py(self, project_name: str, entities: List[DomainEntity]) -> GeneratedFile:
        return self.python_gen._generate_main_py(project_name, entities, enable_ai=True)

    def _generate_requirements(self) -> GeneratedFile:
        return self.python_gen._generate_requirements()

    def _generate_config(self) -> GeneratedFile:
        return self.python_gen._generate_config()

    def _generate_dependencies(self, auth_enabled: bool) -> GeneratedFile:
        return self.python_gen._generate_dependencies(auth_enabled)

    def _generate_background_tasks(self) -> GeneratedFile:
        return self.python_gen._generate_background_tasks()

    def _generate_pydantic_schemas(self, entity: DomainEntity) -> GeneratedFile:
        return self.python_gen._generate_pydantic_schemas(entity)

    def _generate_service(self, entity: DomainEntity) -> GeneratedFile:
        return self.python_gen._generate_service(entity)

    def _generate_router(self, entity: DomainEntity) -> GeneratedFile:
        return self.python_gen._generate_router(entity)

    def _generate_ai_agent_router(self) -> GeneratedFile:
        content = """from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.prompt_registry import PromptRegistry

router = APIRouter()
prompt_registry = PromptRegistry()

class AgentExecutionRequest(BaseModel):
    agent_id: str
    prompt_key: str
    parameters: Dict[str, Any] = {}
    mode: str = "mock"
    provider: str = "mock"

class AgentExecutionResponse(BaseModel):
    task_id: str
    status: str
    result: Dict[str, Any]

@router.post("/execute", response_model=AgentExecutionResponse)
async def execute_agent_task(request: AgentExecutionRequest, background_tasks: BackgroundTasks):
    prompt_template = prompt_registry.get_prompt(request.prompt_key)
    formatted_prompt = prompt_template.format(**request.parameters)

    try:
        from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
        from providers.provider_router import ProviderRouter
        from models.execution import Task
        pipeline = AIGovernancePipelineEngine()
        task = Task(name=request.prompt_key, agent=request.agent_id, payload={"prompt": formatted_prompt, "provider": request.provider})
        pipeline.submit_task(task, approval_required=False)
        res = await pipeline.execute_next_task(mode=request.mode)
        if res:
            return AgentExecutionResponse(
                task_id=res.get("id", task.id),
                status=res.get("status", "COMPLETED"),
                result=res.get("result", {})
            )
        return AgentExecutionResponse(task_id=task.id, status="FAILED", result={"error": "Execution queue empty"})
    except ImportError:
        return AgentExecutionResponse(
            task_id="agent_task_1001",
            status="PROVIDER_UNAVAILABLE",
            result={"output": "", "error": "Factory runtime unavailable in isolated container context"}
        )
    except Exception as ex:
        return AgentExecutionResponse(
            task_id="agent_task_1001",
            status="FAILED",
            result={"output": "", "error": str(ex)}
        )

@router.get("/agents")
async def list_available_agents():
    return [
        {"agent_id": "architect_agent", "name": "Architect Intelligence Agent"},
        {"agent_id": "code_gen_agent", "name": "Code Generation Agent"},
        {"agent_id": "quality_agent", "name": "Quality Assurance Agent"}
    ]
"""
        return GeneratedFile(
            path="app/routers/ai_agent_router.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_prompt_registry(self) -> GeneratedFile:
        content = """from typing import Dict

class PromptRegistry:
    def __init__(self):
        self._prompts: Dict[str, str] = {
            "code_analysis": "Analyze the following code for architecture patterns: {code}",
            "refactor_plan": "Generate refactoring plan for entity: {entity_name}",
            "security_audit": "Perform security scan on backend endpoints: {endpoints}"
        }

    def get_prompt(self, key: str) -> str:
        return self._prompts.get(key, "Default prompt template for {entity_name}")

    def register_prompt(self, key: str, template: str) -> None:
        self._prompts[key] = template
"""
        return GeneratedFile(
            path="app/services/prompt_registry.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

