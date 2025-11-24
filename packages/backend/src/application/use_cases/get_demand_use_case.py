"""
Get Demand Use Case

IAD-8: Use Cases + DTOs
"""

from src.application.dtos.demand_dtos import DemandOutput
from src.application.interfaces.i_demand_repository import IDemandRepository
from src.domain.exceptions import DemandNotFoundError


class GetDemandUseCase:
    """
    Use Case for retrieving a Demand by ID.

    Business Rules:
    - Demand must exist
    - Returns complete demand data
    """

    def __init__(self, demand_repository: IDemandRepository):
        """
        Initialize use case with required dependencies.

        Args:
            demand_repository: Repository interface for Demand persistence
        """
        self._demand_repo = demand_repository

    async def execute(self, demand_id: str) -> DemandOutput:
        """
        Execute the use case to get a demand by ID.

        Steps:
        1. Retrieve demand from repository
        2. Raise error if not found
        3. Return output DTO

        Args:
            demand_id: ID of the demand to retrieve

        Returns:
            DemandOutput with demand data

        Raises:
            DemandNotFoundError: If demand does not exist
        """
        # 1. Retrieve demand from repository
        demand = await self._demand_repo.get_by_id(demand_id)

        # 2. Raise error if not found
        if demand is None:
            raise DemandNotFoundError(demand_id)

        # 3. Return output DTO
        return DemandOutput.from_entity(demand)
