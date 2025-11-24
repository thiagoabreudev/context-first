"""
Project API Schemas

Pydantic models for Project endpoints request/response validation.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class CreateProjectRequest(BaseModel):
    """Request body for POST /api/v1/projects"""

    name: str = Field(
        ..., min_length=3, max_length=100, description="Project name"
    )
    description: str = Field(..., min_length=1, description="Project description")
    context_budget_max_tokens: Optional[int] = Field(
        default=200000, gt=0, description="Maximum context budget tokens"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "My AI Project",
                "description": "An AI-powered feature",
                "context_budget_max_tokens": 200000,
            }
        }
    )


class UpdateProjectRequest(BaseModel):
    """Request body for PUT /api/v1/projects/{project_id}"""

    name: Optional[str] = Field(
        default=None, min_length=3, max_length=100, description="Project name"
    )
    description: Optional[str] = Field(
        default=None, min_length=1, description="Project description"
    )
    context_budget_max_tokens: Optional[int] = Field(
        default=None, gt=0, description="Maximum context budget tokens"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Updated Project Name",
                "description": "Updated description",
                "context_budget_max_tokens": 300000,
            }
        }
    )


class ProjectResponse(BaseModel):
    """Response model for Project endpoints"""

    id: str
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int
    context_budget_used_tokens: int
    created_at: str
    updated_at: Optional[str] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "proj_a1b2c3d4e5f6",
                "name": "My AI Project",
                "description": "An AI-powered feature",
                "owner_id": "user_123",
                "context_budget_max_tokens": 200000,
                "context_budget_used_tokens": 0,
                "created_at": "2025-11-24T21:00:00Z",
                "updated_at": None,
            }
        }
    )


class ProjectListResponse(BaseModel):
    """Response model for GET /api/v1/projects"""

    projects: list[ProjectResponse]
    total: int

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "projects": [
                    {
                        "id": "proj_a1b2c3d4e5f6",
                        "name": "My AI Project",
                        "description": "An AI-powered feature",
                        "owner_id": "user_123",
                        "context_budget_max_tokens": 200000,
                        "context_budget_used_tokens": 0,
                        "created_at": "2025-11-24T21:00:00Z",
                        "updated_at": None,
                    }
                ],
                "total": 1,
            }
        }
    )
