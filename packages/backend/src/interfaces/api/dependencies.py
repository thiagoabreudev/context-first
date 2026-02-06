"""
FastAPI Dependencies

Dependency Injection configuration for Use Cases and Repositories.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

# Use Cases
from src.application.use_cases.create_project_use_case import CreateProjectUseCase
from src.application.use_cases.get_project_use_case import GetProjectUseCase
from src.application.use_cases.update_project_use_case import UpdateProjectUseCase
from src.application.use_cases.delete_project_use_case import DeleteProjectUseCase
from src.application.use_cases.create_demand_use_case import CreateDemandUseCase
from src.application.use_cases.get_demand_use_case import GetDemandUseCase
from src.application.use_cases.update_demand_use_case import UpdateDemandUseCase
from src.application.use_cases.transition_demand_status_use_case import (
    TransitionDemandStatusUseCase,
)
from src.application.use_cases.delete_demand_use_case import DeleteDemandUseCase

# Repository Interfaces
from src.application.interfaces.i_project_repository import IProjectRepository
from src.application.interfaces.i_demand_repository import IDemandRepository

# MongoDB Repository Implementations
from src.infrastructure.persistence.mongodb.mongo_project_repository import (
    MongoProjectRepository,
)
from src.infrastructure.persistence.mongodb.mongo_demand_repository import (
    MongoDemandRepository,
)
from src.infrastructure.config.database import get_database


# === Dependency Injection Providers ===


def get_project_repository(
    db: Annotated[AsyncIOMotorDatabase, Depends(get_database)]
) -> IProjectRepository:
    """Provide Project Repository instance"""
    return MongoProjectRepository(db)


def get_demand_repository(
    db: Annotated[AsyncIOMotorDatabase, Depends(get_database)]
) -> IDemandRepository:
    """Provide Demand Repository instance"""
    return MongoDemandRepository(db)


# === Use Case Dependencies ===


def get_create_project_use_case(
    repo: Annotated[IProjectRepository, Depends(get_project_repository)]
) -> CreateProjectUseCase:
    return CreateProjectUseCase(repo)


def get_get_project_use_case(
    repo: Annotated[IProjectRepository, Depends(get_project_repository)]
) -> GetProjectUseCase:
    return GetProjectUseCase(repo)


def get_update_project_use_case(
    repo: Annotated[IProjectRepository, Depends(get_project_repository)]
) -> UpdateProjectUseCase:
    return UpdateProjectUseCase(repo)


def get_delete_project_use_case(
    repo: Annotated[IProjectRepository, Depends(get_project_repository)]
) -> DeleteProjectUseCase:
    return DeleteProjectUseCase(repo)


def get_create_demand_use_case(
    demand_repo: Annotated[IDemandRepository, Depends(get_demand_repository)],
    project_repo: Annotated[IProjectRepository, Depends(get_project_repository)],
) -> CreateDemandUseCase:
    return CreateDemandUseCase(demand_repo, project_repo)


def get_get_demand_use_case(
    repo: Annotated[IDemandRepository, Depends(get_demand_repository)]
) -> GetDemandUseCase:
    return GetDemandUseCase(repo)


def get_update_demand_use_case(
    repo: Annotated[IDemandRepository, Depends(get_demand_repository)]
) -> UpdateDemandUseCase:
    return UpdateDemandUseCase(repo)


def get_transition_demand_status_use_case(
    repo: Annotated[IDemandRepository, Depends(get_demand_repository)]
) -> TransitionDemandStatusUseCase:
    return TransitionDemandStatusUseCase(repo)


def get_delete_demand_use_case(
    repo: Annotated[IDemandRepository, Depends(get_demand_repository)]
) -> DeleteDemandUseCase:
    return DeleteDemandUseCase(repo)


# === Authentication ===


async def get_current_user_id(
    authorization: Annotated[str | None, Header()] = None
) -> str:
    """
    Extract user ID from JWT token.

    For MVP, returns mock user. Will integrate with Clerk in Phase 2.
    """
    # TODO: Integrate with Clerk JWT validation in Phase 2
    if authorization and authorization.startswith("Bearer "):
        # For now, return mock user ID
        return "user_123"

    # For development without auth
    return "user_dev"
