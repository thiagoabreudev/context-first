"""
Demand DTOs (Data Transfer Objects)

Input/Output DTOs for Demand use cases.
IAD-8: Use Cases + DTOs
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.domain.entities.demand import Demand
from src.domain.value_objects.demand_status import DemandStatus


@dataclass
class CreateDemandInput:
    """
    Input DTO for creating a new Demand.

    Note: Demand does NOT have its own context_budget.
    It uses the Project's context_budget.

    Attributes:
        project_id: ID of the project this demand belongs to
        title: Demand title
        description: Detailed demand description
        owner_id: ID of the user who owns this demand
    """

    project_id: str
    title: str
    description: str
    owner_id: str


@dataclass
class UpdateDemandInput:
    """
    Input DTO for updating an existing Demand.

    Supports partial updates - all fields except ID are optional.
    Note: Status is updated via TransitionDemandStatusUseCase, not here.

    Attributes:
        id: Demand ID (required)
        title: New demand title (optional)
        description: New demand description (optional)
    """

    id: str
    title: Optional[str] = None
    description: Optional[str] = None


@dataclass
class TransitionDemandStatusInput:
    """
    Input DTO for transitioning Demand status.

    Separate from UpdateDemandInput to follow SRP (Single Responsibility Principle).

    Attributes:
        id: Demand ID (required)
        new_status: Target status to transition to
    """

    id: str
    new_status: DemandStatus


@dataclass
class DemandOutput:
    """
    Output DTO for Demand operations.

    Always contains all fields (complete entity representation).

    Attributes:
        id: Demand ID
        project_id: Parent project ID
        title: Demand title
        description: Demand description
        owner_id: Owner user ID
        status: Current demand status
        created_at: Creation timestamp
        updated_at: Last update timestamp (optional)
    """

    id: str
    project_id: str
    title: str
    description: str
    owner_id: str
    status: str  # String representation of DemandStatus for JSON serialization
    created_at: datetime
    updated_at: Optional[datetime]

    @classmethod
    def from_entity(cls, demand: Demand) -> "DemandOutput":
        """
        Factory method to create DTO from Domain Entity.

        Args:
            demand: Demand domain entity

        Returns:
            DemandOutput with all fields populated from entity
        """
        return cls(
            id=demand.id,
            project_id=demand.project_id,
            title=demand.title,
            description=demand.description,
            owner_id=demand.owner_id,
            status=demand.status.value,  # Convert enum to string
            created_at=demand.created_at,
            updated_at=demand.updated_at,
        )
