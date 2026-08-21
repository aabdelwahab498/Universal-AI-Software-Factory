"""
Python Backend Code Generator (v1.0.0)
Canonical Python Backend Factory generating generic Python FastAPI microservices:
Routers, Pydantic v2 Schemas, Services, Dependency Injection, and Background Tasks.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator


class PythonBackendGenerator:
    """
    Generates production-grade FastAPI microservices.
    Owned by factory_python.
    """

    def __init__(self, domain_gen: Optional[DomainCodeGenerator] = None) -> None:
        self.domain_gen = domain_gen or DomainCodeGenerator()

    def generate_fastapi_project(
        self,
        project_name: str,
        entities: List[DomainEntity],
        auth_enabled: bool = True,
        enable_ai: bool = False
    ) -> List[GeneratedFile]:
        """
        Generates full FastAPI application files.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []

        # 1. Main & Requirements / Config / Dependencies
        files.append(self._generate_main_py(project_name, entities, enable_ai=enable_ai))
        files.append(self._generate_requirements())
        files.append(self._generate_config())
        files.append(self._generate_dependencies(auth_enabled))

        # 2. Background Tasks
        files.append(self._generate_background_tasks())

        # 3. Entity Specific Routers, Schemas, Services
        for entity in entities:
            # Domain Layer
            files.extend(self.domain_gen.generate_domain_layer(entity, language="python"))
            # API & Service Layers
            files.append(self._generate_pydantic_schemas(entity))
            files.append(self._generate_service(entity))
            files.append(self._generate_router(entity))

        return files

    def _generate_main_py(
        self,
        project_name: str,
        entities: List[DomainEntity],
        enable_ai: bool = False
    ) -> GeneratedFile:
        router_imports = []
        router_includes = []
        for e in entities:
            name_lower = e.entity_name.lower()
            router_imports.append(f"from app.routers import {name_lower}_router")
            router_includes.append(f"app.include_router({name_lower}_router.router, prefix='/api/v1/{name_lower}s', tags=['{e.entity_name}s'])")

        if enable_ai:
            router_imports.insert(0, "from app.routers import ai_agent_router")

        imports_str = "\n".join(router_imports)
        includes_str = "\n".join(router_includes)

        ai_include_str = '\n\n# Register AI Agent Router\napp.include_router(ai_agent_router.router, prefix="/api/v1/ai", tags=["AI Agents"])' if enable_ai else ''

        content = f"""from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
{imports_str}

app = FastAPI(
    title="{project_name} AI Service API",
    version="1.0.0",
    description="Production-ready FastAPI engine with AI Agent integration.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["System"])
async def health_check():
    return {{"status": "HEALTHY", "service": "{project_name}", "module_file": __file__}}

# Register Entity Routers
{includes_str}{ai_include_str}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
        return GeneratedFile(
            path="app/main.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_requirements(self) -> GeneratedFile:
        content = """fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
sqlalchemy>=2.0.0
asyncpg>=0.29.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
httpx>=0.25.0
"""
        return GeneratedFile(
            path="requirements.txt",
            content=content.strip(),
            file_type="CONFIG",
            platform="FASTAPI"
        )

    def _generate_config(self) -> GeneratedFile:
        content = """from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "FastAPI Software Production Engine"
    environment: str = "development"
    secret_key: str = "SuperSecretKeyForFactoryFastAPI123456"
    database_url: str = "sqlite+aiosqlite:///./app.db"
    redis_url: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"

settings = Settings()
"""
        return GeneratedFile(
            path="app/core/config.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_dependencies(self, auth_enabled: bool) -> GeneratedFile:
        content = """from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

async def get_db_session() -> AsyncGenerator[None, None]:
    # Placeholder session generator yields connection
    yield None

async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return {"user_id": "system_user", "email": "admin@factory.ai"}
"""
        return GeneratedFile(
            path="app/core/dependencies.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_background_tasks(self) -> GeneratedFile:
        content = """import asyncio
import logging

logger = logging.getLogger("background_tasks")

async def process_async_code_generation(task_id: str, project_name: str) -> None:
    logger.info(f"Starting async background code generation for task: {task_id}")
    await asyncio.sleep(0.1)
    logger.info(f"Completed background code generation for project: {project_name}")
"""
        return GeneratedFile(
            path="app/services/background_tasks.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_pydantic_schemas(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        field_defs = []
        for f in entity.fields:
            py_type = self.domain_gen._map_to_python_type(f.field_type)
            req = "" if f.is_required else " | None = None"
            field_defs.append(f"    {f.field_name.lower()}: {py_type}{req}")

        fields_str = "\n".join(field_defs) if field_defs else "    pass"
        content = f"""from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class {name}Base(BaseModel):
{fields_str}

class Create{name}Schema({name}Base):
    pass

class Update{name}Schema(BaseModel):
    pass

class {name}Response({name}Base):
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
"""
        return GeneratedFile(
            path=f"app/schemas/{name.lower()}_schema.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_service(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""from typing import List, Optional
from app.domain.entities.{name.lower()} import {name}
from app.schemas.{name.lower()}_schema import Create{name}Schema

class {name}Service:
    def __init__(self):
        self._items: List[{name}] = []

    async def get_all(self, page: int = 1, page_size: int = 10) -> List[{name}]:
        return self._items[(page - 1) * page_size : page * page_size]

    async def get_by_id(self, item_id: str) -> Optional[{name}]:
        for item in self._items:
            if item.id == item_id:
                return item
        return None

    async def create(self, schema: Create{name}Schema) -> {name}:
        entity = {name}()
        self._items.append(entity)
        return entity
"""
        return GeneratedFile(
            path=f"app/services/{name.lower()}_service.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_router(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        name_lower = name.lower()
        content = f"""from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from app.schemas.{name_lower}_schema import {name}Response, Create{name}Schema
from app.services.{name_lower}_service import {name}Service

router = APIRouter()
service = {name}Service()

@router.get("/", response_model=List[{name}Response])
async def get_all_{name_lower}s(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100)):
    return await service.get_all(page=page, page_size=page_size)

@router.get("/{{item_id}}", response_model={name}Response)
async def get_{name_lower}_by_id(item_id: str):
    item = await service.get_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="{name} not found")
    return item

@router.post("/", response_model={name}Response, status_code=201)
async def create_{name_lower}(schema: Create{name}Schema):
    return await service.create(schema)
"""
        return GeneratedFile(
            path=f"app/routers/{name_lower}_router.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )
