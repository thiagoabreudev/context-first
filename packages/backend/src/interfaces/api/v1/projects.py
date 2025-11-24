"""
Projects API Router

REST endpoints for Project CRUD operations.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.project_dtos import (
    CreateProjectInput,
    UpdateProjectInput,
    ProjectOutput,
)
from src.application.use_cases.create_project_use_case import CreateProjectUseCase
from src.application.use_cases.get_project_use_case import GetProjectUseCase
from src.application.use_cases.update_project_use_case import UpdateProjectUseCase
from src.application.use_cases.delete_project_use_case import DeleteProjectUseCase
from src.domain.exceptions import ProjectNotFoundError, DomainException
from src.interfaces.api.dependencies import (
    get_create_project_use_case,
    get_get_project_use_case,
    get_update_project_use_case,
    get_delete_project_use_case,
    get_current_user_id,
    get_project_repository,
)
from src.interfaces.api.v1.schemas.project_schemas import (
    CreateProjectRequest,
    UpdateProjectRequest,
    ProjectResponse,
    ProjectListResponse,
)
from src.application.interfaces.i_project_repository import IProjectRepository


router = APIRouter(prefix="/api/v1/projects", tags=["Projects"])


def _map_project_output_to_response(output: ProjectOutput) -> ProjectResponse:
    """Convert ProjectOutput DTO to API response"""
    return ProjectResponse(
        id=output.id,
        name=output.name,
        description=output.description,
        owner_id=output.owner_id,
        context_budget_max_tokens=output.context_budget_max_tokens,
        context_budget_used_tokens=output.context_budget_used_tokens,
        created_at=output.created_at.isoformat() if output.created_at else "",
        updated_at=output.updated_at.isoformat() if output.updated_at else None,
    )


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Creates a new project with default context budget",
)
async def create_project(
    request: CreateProjectRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[CreateProjectUseCase, Depends(get_create_project_use_case)],
):
    """
    Create a new project.

    - **name**: Project name (3-100 chars)
    - **description**: Project description
    - **context_budget_max_tokens**: Maximum context budget (default: 200000)
    """
    try:
        input_dto = CreateProjectInput(
            name=request.name,
            description=request.description,
            owner_id=user_id,
            context_budget_max_tokens=request.context_budget_max_tokens or 200000,
        )

        output = await use_case.execute(input_dto)
        return _map_project_output_to_response(output)

    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.get(
    "",
    response_model=ProjectListResponse,
    summary="List user's projects",
    description="Retrieve all projects owned by the current user",
)
async def list_projects(
    user_id: Annotated[str, Depends(get_current_user_id)],
    repo: Annotated[IProjectRepository, Depends(get_project_repository)],
):
    """
    List all projects for the current user.

    Returns a list of projects with pagination info.
    """
    try:
        # For now, directly use repository (will add ListProjectsUseCase in future)
        projects = await repo.get_by_owner(user_id)

        responses = [
            _map_project_output_to_response(ProjectOutput.from_entity(p))
            for p in projects
        ]

        return ProjectListResponse(projects=responses, total=len(responses))

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get project by ID",
    description="Retrieve a single project by its ID",
)
async def get_project(
    project_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[GetProjectUseCase, Depends(get_get_project_use_case)],
):
    """
    Get a project by ID.

    - **project_id**: Project identifier (e.g., proj_a1b2c3d4e5f6)
    """
    try:
        output = await use_case.execute(project_id)
        return _map_project_output_to_response(output)

    except ProjectNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update project",
    description="Update project name, description, or context budget",
)
async def update_project(
    project_id: str,
    request: UpdateProjectRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[UpdateProjectUseCase, Depends(get_update_project_use_case)],
):
    """
    Update a project.

    - **project_id**: Project identifier
    - **name**: New project name (optional)
    - **description**: New description (optional)
    - **context_budget_max_tokens**: New maximum budget (optional)
    """
    try:
        input_dto = UpdateProjectInput(
            id=project_id,
            name=request.name,
            description=request.description,
            context_budget_max_tokens=request.context_budget_max_tokens,
        )

        output = await use_case.execute(input_dto)
        return _map_project_output_to_response(output)

    except ProjectNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project",
    description="Delete a project by ID",
)
async def delete_project(
    project_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[DeleteProjectUseCase, Depends(get_delete_project_use_case)],
):
    """
    Delete a project.

    - **project_id**: Project identifier

    Returns 204 No Content on success.
    """
    try:
        await use_case.execute(project_id)
        return None

    except ProjectNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
