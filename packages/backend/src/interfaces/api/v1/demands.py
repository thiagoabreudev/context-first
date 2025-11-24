"""
Demands API Router

REST endpoints for Demand CRUD operations.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.demand_dtos import (
    CreateDemandInput,
    UpdateDemandInput,
    TransitionDemandStatusInput,
    DemandOutput,
)
from src.application.use_cases.create_demand_use_case import CreateDemandUseCase
from src.application.use_cases.get_demand_use_case import GetDemandUseCase
from src.application.use_cases.update_demand_use_case import UpdateDemandUseCase
from src.application.use_cases.transition_demand_status_use_case import (
    TransitionDemandStatusUseCase,
)
from src.application.use_cases.delete_demand_use_case import DeleteDemandUseCase
from src.domain.exceptions import (
    DemandNotFoundError,
    ProjectNotFoundError,
    DomainException,
)
from src.domain.value_objects.demand_status import DemandStatus
from src.interfaces.api.dependencies import (
    get_create_demand_use_case,
    get_get_demand_use_case,
    get_update_demand_use_case,
    get_transition_demand_status_use_case,
    get_delete_demand_use_case,
    get_current_user_id,
    get_demand_repository,
)
from src.interfaces.api.v1.schemas.demand_schemas import (
    CreateDemandRequest,
    UpdateDemandRequest,
    TransitionDemandStatusRequest,
    DemandResponse,
    DemandListResponse,
)
from src.application.interfaces.i_demand_repository import IDemandRepository


router = APIRouter(tags=["Demands"])


def _map_demand_output_to_response(output: DemandOutput) -> DemandResponse:
    """Convert DemandOutput DTO to API response"""
    return DemandResponse(
        id=output.id,
        project_id=output.project_id,
        title=output.title,
        description=output.description,
        owner_id=output.owner_id,
        status=output.status,
        created_at=output.created_at.isoformat() if output.created_at else "",
        updated_at=output.updated_at.isoformat() if output.updated_at else None,
    )


@router.post(
    "/api/v1/projects/{project_id}/demands",
    response_model=DemandResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new demand",
    description="Creates a new demand within a project",
)
async def create_demand(
    project_id: str,
    request: CreateDemandRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[CreateDemandUseCase, Depends(get_create_demand_use_case)],
):
    """
    Create a new demand.

    - **project_id**: Parent project identifier
    - **title**: Demand title (3-200 chars)
    - **description**: Demand description
    """
    try:
        input_dto = CreateDemandInput(
            project_id=project_id,
            title=request.title,
            description=request.description,
            owner_id=user_id,
        )

        output = await use_case.execute(input_dto)
        return _map_demand_output_to_response(output)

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


@router.get(
    "/api/v1/projects/{project_id}/demands",
    response_model=DemandListResponse,
    summary="List project demands",
    description="Retrieve all demands for a specific project",
)
async def list_project_demands(
    project_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    repo: Annotated[IDemandRepository, Depends(get_demand_repository)],
):
    """
    List all demands for a project.

    - **project_id**: Parent project identifier

    Returns a list of demands with pagination info.
    """
    try:
        # For now, directly use repository (will add ListDemandsUseCase in future)
        demands = await repo.get_by_project(project_id)

        responses = [
            _map_demand_output_to_response(DemandOutput.from_entity(d))
            for d in demands
        ]

        return DemandListResponse(demands=responses, total=len(responses))

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.get(
    "/api/v1/demands/{demand_id}",
    response_model=DemandResponse,
    summary="Get demand by ID",
    description="Retrieve a single demand by its ID",
)
async def get_demand(
    demand_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[GetDemandUseCase, Depends(get_get_demand_use_case)],
):
    """
    Get a demand by ID.

    - **demand_id**: Demand identifier (e.g., dem_x1y2z3a4b5c6)
    """
    try:
        output = await use_case.execute(demand_id)
        return _map_demand_output_to_response(output)

    except DemandNotFoundError as e:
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
    "/api/v1/demands/{demand_id}",
    response_model=DemandResponse,
    summary="Update demand",
    description="Update demand title or description",
)
async def update_demand(
    demand_id: str,
    request: UpdateDemandRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[UpdateDemandUseCase, Depends(get_update_demand_use_case)],
):
    """
    Update a demand.

    - **demand_id**: Demand identifier
    - **title**: New title (optional)
    - **description**: New description (optional)
    """
    try:
        input_dto = UpdateDemandInput(
            id=demand_id, title=request.title, description=request.description
        )

        output = await use_case.execute(input_dto)
        return _map_demand_output_to_response(output)

    except DemandNotFoundError as e:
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


@router.patch(
    "/api/v1/demands/{demand_id}/status",
    response_model=DemandResponse,
    summary="Transition demand status",
    description="Advance demand to next status in SPARC+DD workflow",
)
async def transition_demand_status(
    demand_id: str,
    request: TransitionDemandStatusRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[
        TransitionDemandStatusUseCase, Depends(get_transition_demand_status_use_case)
    ],
):
    """
    Transition demand status.

    - **demand_id**: Demand identifier
    - **new_status**: Target status (draft, spec_approved, architecture_done, code_complete, pr_merged)

    Status must follow SPARC+DD workflow sequence.
    """
    try:
        # Validate and convert status string to enum
        try:
            new_status = DemandStatus(request.new_status.lower())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {request.new_status}. Must be one of: draft, spec_approved, architecture_done, code_complete, pr_merged",
            )

        input_dto = TransitionDemandStatusInput(id=demand_id, new_status=new_status)

        output = await use_case.execute(input_dto)
        return _map_demand_output_to_response(output)

    except DemandNotFoundError as e:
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
    "/api/v1/demands/{demand_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete demand",
    description="Delete a demand by ID",
)
async def delete_demand(
    demand_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    use_case: Annotated[DeleteDemandUseCase, Depends(get_delete_demand_use_case)],
):
    """
    Delete a demand.

    - **demand_id**: Demand identifier

    Returns 204 No Content on success.
    """
    try:
        await use_case.execute(demand_id)
        return None

    except DemandNotFoundError as e:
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
