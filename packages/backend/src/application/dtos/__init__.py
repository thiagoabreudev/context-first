"""
Application Layer - DTOs (Data Transfer Objects)

Input/Output DTOs for use cases.
IAD-8: Use Cases + DTOs
"""

from .project_dtos import (
    CreateProjectInput,
    UpdateProjectInput,
    ProjectOutput,
)

from .demand_dtos import (
    CreateDemandInput,
    UpdateDemandInput,
    TransitionDemandStatusInput,
    DemandOutput,
)

__all__ = [
    # Project DTOs
    "CreateProjectInput",
    "UpdateProjectInput",
    "ProjectOutput",
    # Demand DTOs
    "CreateDemandInput",
    "UpdateDemandInput",
    "TransitionDemandStatusInput",
    "DemandOutput",
]
