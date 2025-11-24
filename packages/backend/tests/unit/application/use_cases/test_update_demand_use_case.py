"""
Unit tests for UpdateDemandUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.update_demand_use_case import UpdateDemandUseCase
from src.application.dtos.demand_dtos import UpdateDemandInput
from src.domain.exceptions import DemandNotFoundError


@pytest.mark.asyncio
class TestUpdateDemandUseCase:
    """Test suite for UpdateDemandUseCase"""

    async def test_execute_success_full_update(self, mock_demand_repo, sample_demand):
        """Should successfully update all fields"""
        # Arrange
        input_dto = UpdateDemandInput(
            id="dem_test123456",
            title="Updated Title",
            description="Updated Description",
        )

        mock_demand_repo.get_by_id.return_value = sample_demand
        mock_demand_repo.update.return_value = sample_demand
        use_case = UpdateDemandUseCase(mock_demand_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        mock_demand_repo.get_by_id.assert_called_once_with("dem_test123456")
        mock_demand_repo.update.assert_called_once()

        updated_demand = mock_demand_repo.update.call_args[0][0]
        assert updated_demand.title == "Updated Title"
        assert updated_demand.description == "Updated Description"
        assert updated_demand.updated_at is not None

    async def test_execute_partial_update_title_only(
        self, mock_demand_repo, sample_demand
    ):
        """Should update only title when description is None"""
        # Arrange
        input_dto = UpdateDemandInput(id="dem_test123456", title="Updated Title")

        mock_demand_repo.get_by_id.return_value = sample_demand
        mock_demand_repo.update.return_value = sample_demand
        use_case = UpdateDemandUseCase(mock_demand_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_demand = mock_demand_repo.update.call_args[0][0]
        assert updated_demand.title == "Updated Title"
        assert updated_demand.description == "Test Description"  # Unchanged

    async def test_execute_demand_not_found(self, mock_demand_repo):
        """Should raise DemandNotFoundError if demand does not exist"""
        # Arrange
        input_dto = UpdateDemandInput(id="dem_nonexistent", title="Updated")

        mock_demand_repo.get_by_id.return_value = None
        use_case = UpdateDemandUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(DemandNotFoundError):
            await use_case.execute(input_dto)

        mock_demand_repo.update.assert_not_called()

    async def test_execute_empty_title_raises_error(self, mock_demand_repo, sample_demand):
        """Should raise ValueError if title is empty"""
        # Arrange
        input_dto = UpdateDemandInput(id="dem_test123456", title="")

        mock_demand_repo.get_by_id.return_value = sample_demand
        use_case = UpdateDemandUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="title cannot be empty"):
            await use_case.execute(input_dto)

        mock_demand_repo.update.assert_not_called()
