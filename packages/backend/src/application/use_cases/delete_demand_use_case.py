"""
Delete Demand Use Case

IAD-8: Use Cases + DTOs
"""

from src.application.interfaces.i_demand_repository import IDemandRepository
from src.domain.exceptions import DemandNotFoundError


class DeleteDemandUseCase:
    """
    Use Case for deleting a Demand.

    Business Rules:
    - Demand must exist
    - Deletion is allowed regardless of status (MVP simplicity)
    - Phase 2: Consider preventing deletion of demands in certain statuses
    """

    def __init__(self, demand_repository: IDemandRepository):
        """
        Initialize use case with required dependencies.

        Args:
            demand_repository: Repository interface for Demand persistence
        """
        self._demand_repo = demand_repository

    async def execute(self, demand_id: str) -> None:
        """
        Execute the use case to delete a demand.

        Steps:
        1. Verify demand exists
        2. Raise error if not found
        3. Delete via repository

        Args:
            demand_id: ID of the demand to delete

        Returns:
            None (successful deletion)

        Raises:
            DemandNotFoundError: If demand does not exist
        """
        # 1. Verify demand exists
        demand = await self._demand_repo.get_by_id(demand_id)

        # 2. Raise error if not found
        if demand is None:
            raise DemandNotFoundError(demand_id)

        # 3. Delete via repository
        await self._demand_repo.delete(demand_id)
