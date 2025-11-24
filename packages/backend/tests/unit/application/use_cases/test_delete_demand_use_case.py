"""
Unit tests for DeleteDemandUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.delete_demand_use_case import DeleteDemandUseCase
from src.domain.exceptions import DemandNotFoundError


@pytest.mark.asyncio
class TestDeleteDemandUseCase:
    """Test suite for DeleteDemandUseCase"""

    async def test_execute_success(self, mock_demand_repo, sample_demand):
        """Should successfully delete an existing demand"""
        # Arrange
        mock_demand_repo.get_by_id.return_value = sample_demand
        mock_demand_repo.delete.return_value = None
        use_case = DeleteDemandUseCase(mock_demand_repo)

        # Act
        result = await use_case.execute("dem_test123456")

        # Assert
        assert result is None  # Delete returns None
        mock_demand_repo.get_by_id.assert_called_once_with("dem_test123456")
        mock_demand_repo.delete.assert_called_once_with("dem_test123456")

    async def test_execute_demand_not_found(self, mock_demand_repo):
        """Should raise DemandNotFoundError if demand does not exist"""
        # Arrange
        mock_demand_repo.get_by_id.return_value = None
        use_case = DeleteDemandUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(DemandNotFoundError) as exc_info:
            await use_case.execute("dem_nonexistent")

        assert exc_info.value.demand_id == "dem_nonexistent"

        # Verify delete was not called
        mock_demand_repo.delete.assert_not_called()
