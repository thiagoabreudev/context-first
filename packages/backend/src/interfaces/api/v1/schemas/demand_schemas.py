"""
Demand API Schemas

Pydantic models for Demand endpoints request/response validation.
"""

from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class CreateDemandRequest(BaseModel):
    """Request body for POST /api/v1/projects/{project_id}/demands"""

    title: str = Field(..., min_length=3, max_length=200, description="Demand title")
    description: str = Field(..., min_length=1, description="Demand description")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Implement user authentication",
                "description": "Add JWT-based authentication with Clerk",
            }
        }
    )


class UpdateDemandRequest(BaseModel):
    """Request body for PUT /api/v1/demands/{demand_id}"""

    title: Optional[str] = Field(
        default=None, min_length=3, max_length=200, description="Demand title"
    )
    description: Optional[str] = Field(
        default=None, min_length=1, description="Demand description"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated title",
                "description": "Updated description",
            }
        }
    )


class TransitionDemandStatusRequest(BaseModel):
    """Request body for PATCH /api/v1/demands/{demand_id}/status"""

    new_status: str = Field(
        ...,
        description="New status (draft, spec_approved, architecture_done, code_complete, pr_merged)",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"new_status": "spec_approved"}
        }
    )


class DemandResponse(BaseModel):
    """Response model for Demand endpoints"""

    id: str
    project_id: str
    title: str
    description: str
    owner_id: str
    status: str
    created_at: str
    updated_at: Optional[str] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "dem_x1y2z3a4b5c6",
                "project_id": "proj_a1b2c3d4e5f6",
                "title": "Implement user authentication",
                "description": "Add JWT-based authentication with Clerk",
                "owner_id": "user_123",
                "status": "draft",
                "created_at": "2025-11-24T21:00:00Z",
                "updated_at": None,
            }
        }
    )


class DemandListResponse(BaseModel):
    """Response model for GET /api/v1/projects/{project_id}/demands"""

    demands: list[DemandResponse]
    total: int

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "demands": [
                    {
                        "id": "dem_x1y2z3a4b5c6",
                        "project_id": "proj_a1b2c3d4e5f6",
                        "title": "Implement user authentication",
                        "description": "Add JWT-based authentication with Clerk",
                        "owner_id": "user_123",
                        "status": "draft",
                        "created_at": "2025-11-24T21:00:00Z",
                        "updated_at": None,
                    }
                ],
                "total": 1,
            }
        }
    )
