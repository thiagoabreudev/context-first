"""
Project DTOs (Data Transfer Objects)

Input/Output DTOs for Project use cases.
IAD-8: Use Cases + DTOs
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.domain.entities.project import Project


@dataclass
class CreateProjectInput:
    """
    Input DTO for creating a new Project.

    Attributes:
        name: Project name
        description: Project description
        owner_id: ID of the user who owns the project
        context_budget_max_tokens: Maximum tokens for context budget (default: 200000)
    """

    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int = 200000


@dataclass
class UpdateProjectInput:
    """
    Input DTO for updating an existing Project.

    Supports partial updates - all fields except ID are optional.

    Attributes:
        id: Project ID (required)
        name: New project name (optional)
        description: New project description (optional)
        context_budget_max_tokens: New max tokens for context budget (optional)
    """

    id: str
    name: Optional[str] = None
    description: Optional[str] = None
    context_budget_max_tokens: Optional[int] = None


@dataclass
class ProjectOutput:
    """
    Output DTO for Project operations.

    Always contains all fields (complete entity representation).

    Attributes:
        id: Project ID
        name: Project name
        description: Project description
        owner_id: Owner user ID
        context_budget_max_tokens: Maximum tokens allowed
        context_budget_used_tokens: Tokens currently used
        context_budget_remaining_tokens: Tokens still available
        created_at: Creation timestamp
        updated_at: Last update timestamp (optional)
    """

    id: str
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int
    context_budget_used_tokens: int
    context_budget_remaining_tokens: int
    created_at: datetime
    updated_at: Optional[datetime]

    @classmethod
    def from_entity(cls, project: Project) -> "ProjectOutput":
        """
        Factory method to create DTO from Domain Entity.

        Args:
            project: Project domain entity

        Returns:
            ProjectOutput with all fields populated from entity
        """
        return cls(
            id=project.id,
            name=project.name,
            description=project.description,
            owner_id=project.owner_id,
            context_budget_max_tokens=project.context_budget.max_tokens,
            context_budget_used_tokens=project.context_budget.used_tokens,
            context_budget_remaining_tokens=project.context_budget.remaining_tokens,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )
