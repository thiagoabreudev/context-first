"""
Unit tests for GetDemandUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.get_demand_use_case import GetDemandUseCase
from src.domain.exceptions import DemandNotFoundError


@pytest.mark.asyncio
class TestGetDemandUseCase:
    """Test suite for GetDemandUseCase"""

    async def test_execute_success(self, mock_demand_repo, sample_demand):
        """Should successfully retrieve an existing demand"""
        # Arrange
        mock_demand_repo.get_by_id.return_value = sample_demand
        use_case = GetDemandUseCase(mock_demand_repo)

        # Act
        result = await use_case.execute("dem_test123456")

        # Assert
        assert result.id == "dem_test123456"
        assert result.title == "Test Demand"
        assert result.description == "Test Description"

        mock_demand_repo.get_by_id.assert_called_once_with("dem_test123456")

    async def test_execute_demand_not_found(self, mock_demand_repo):
        """Should raise DemandNotFoundError if demand does not exist"""
        # Arrange
        mock_demand_repo.get_by_id.return_value = None
        use_case = GetDemandUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(DemandNotFoundError) as exc_info:
            await use_case.execute("dem_nonexistent")

        assert exc_info.value.demand_id == "dem_nonexistent"
