"""
FastAPI Dependencies

Dependency Injection configuration for Use Cases and Repositories.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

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

# Repository Interfaces (mock implementations for now - will be MongoDB in IAD-4)
from src.application.interfaces.i_project_repository import IProjectRepository
from src.application.interfaces.i_demand_repository import IDemandRepository


# === Mock Repository Implementations (temporary until IAD-4) ===


class MockProjectRepository(IProjectRepository):
    """Mock implementation for testing without MongoDB"""

    def __init__(self):
        self._storage = {}

    async def create(self, project):
        self._storage[project.id] = project
        return project

    async def get_by_id(self, project_id: str):
        return self._storage.get(project_id)

    async def get_by_owner(self, owner_id: str):
        return [p for p in self._storage.values() if p.owner_id == owner_id]

    async def update(self, project):
        if project.id in self._storage:
            self._storage[project.id] = project
            return project
        return None

    async def delete(self, project_id: str):
        if project_id in self._storage:
            del self._storage[project_id]


class MockDemandRepository(IDemandRepository):
    """Mock implementation for testing without MongoDB"""

    def __init__(self):
        self._storage = {}

    async def create(self, demand):
        self._storage[demand.id] = demand
        return demand

    async def get_by_id(self, demand_id: str):
        return self._storage.get(demand_id)

    async def get_by_project(self, project_id: str):
        return [d for d in self._storage.values() if d.project_id == project_id]

    async def update(self, demand):
        if demand.id in self._storage:
            self._storage[demand.id] = demand
            return demand
        return None

    async def delete(self, demand_id: str):
        if demand_id in self._storage:
            del self._storage[demand_id]


# === Dependency Injection Providers ===


def get_project_repository() -> IProjectRepository:
    """Provide Project Repository instance"""
    return MockProjectRepository()


def get_demand_repository() -> IDemandRepository:
    """Provide Demand Repository instance"""
    return MockDemandRepository()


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
