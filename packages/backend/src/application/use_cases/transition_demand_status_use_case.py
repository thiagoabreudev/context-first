"""
Transition Demand Status Use Case

IAD-8: Use Cases + DTOs
"""

from datetime import datetime

from src.application.dtos.demand_dtos import TransitionDemandStatusInput, DemandOutput
from src.application.interfaces.i_demand_repository import IDemandRepository
from src.domain.exceptions import DemandNotFoundError, InvalidStatusTransitionError


class TransitionDemandStatusUseCase:
    """
    Use Case for transitioning Demand status.

    Business Rules:
    - Demand must exist
    - Transition must be valid according to SPARC+DD workflow
    - Domain entity validates transition logic
    - Separate from UpdateDemandUseCase (SRP - Single Responsibility Principle)
    """

    def __init__(self, demand_repository: IDemandRepository):
        """
        Initialize use case with required dependencies.

        Args:
            demand_repository: Repository interface for Demand persistence
        """
        self._demand_repo = demand_repository

    async def execute(self, input_dto: TransitionDemandStatusInput) -> DemandOutput:
        """
        Execute the use case to transition demand status.

        Steps:
        1. Retrieve existing demand
        2. Raise error if not found
        3. Attempt transition (domain validates)
        4. Update timestamp
        5. Persist changes
        6. Return output DTO

        Args:
            input_dto: Input data with target status

        Returns:
            DemandOutput with updated demand data

        Raises:
            DemandNotFoundError: If demand does not exist
            InvalidStatusTransitionError: If transition is not allowed
        """
        # 1. Retrieve existing demand
        demand = await self._demand_repo.get_by_id(input_dto.id)

        # 2. Raise error if not found
        if demand is None:
            raise DemandNotFoundError(input_dto.id)

        # 3. Attempt transition (domain validates)
        # Domain entity's transition_to() will raise InvalidStatusTransitionError if invalid
        demand.transition_to(input_dto.new_status)

        # 4. Update timestamp
        demand.updated_at = datetime.utcnow()

        # 5. Persist changes
        updated_demand = await self._demand_repo.update(demand)

        # 6. Return output DTO
        return DemandOutput.from_entity(updated_demand)
