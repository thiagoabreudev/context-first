"""
Update Demand Use Case

IAD-8: Use Cases + DTOs
"""

from datetime import datetime

from src.application.dtos.demand_dtos import UpdateDemandInput, DemandOutput
from src.application.interfaces.i_demand_repository import IDemandRepository
from src.domain.exceptions import DemandNotFoundError


class UpdateDemandUseCase:
    """
    Use Case for updating an existing Demand.

    Business Rules:
    - Demand must exist
    - Supports partial updates (optional fields)
    - Title cannot be empty if provided
    - Status is updated via TransitionDemandStatusUseCase (not here)
    """

    def __init__(self, demand_repository: IDemandRepository):
        """
        Initialize use case with required dependencies.

        Args:
            demand_repository: Repository interface for Demand persistence
        """
        self._demand_repo = demand_repository

    async def execute(self, input_dto: UpdateDemandInput) -> DemandOutput:
        """
        Execute the use case to update an existing demand.

        Steps:
        1. Retrieve existing demand
        2. Raise error if not found
        3. Validate and apply partial updates
        4. Update timestamp
        5. Persist changes
        6. Return output DTO

        Args:
            input_dto: Input data with fields to update (partial)

        Returns:
            DemandOutput with updated demand data

        Raises:
            DemandNotFoundError: If demand does not exist
            ValueError: If title is empty
        """
        # 1. Retrieve existing demand
        demand = await self._demand_repo.get_by_id(input_dto.id)

        # 2. Raise error if not found
        if demand is None:
            raise DemandNotFoundError(input_dto.id)

        # 3. Validate and apply partial updates

        # Update title if provided
        if input_dto.title is not None:
            if not input_dto.title.strip():
                raise ValueError("Demand title cannot be empty")
            demand.title = input_dto.title.strip()

        # Update description if provided
        if input_dto.description is not None:
            demand.description = input_dto.description

        # 4. Update timestamp
        demand.updated_at = datetime.utcnow()

        # 5. Persist changes
        updated_demand = await self._demand_repo.update(demand)

        # 6. Return output DTO
        return DemandOutput.from_entity(updated_demand)
