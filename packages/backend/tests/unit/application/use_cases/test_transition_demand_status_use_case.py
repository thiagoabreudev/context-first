"""
Unit tests for TransitionDemandStatusUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.transition_demand_status_use_case import (
    TransitionDemandStatusUseCase,
)
from src.application.dtos.demand_dtos import TransitionDemandStatusInput
from src.domain.value_objects.demand_status import DemandStatus
from src.domain.exceptions import DemandNotFoundError, InvalidStatusTransitionError


@pytest.mark.asyncio
class TestTransitionDemandStatusUseCase:
    """Test suite for TransitionDemandStatusUseCase"""

    async def test_execute_success_valid_transition(
        self, mock_demand_repo, sample_demand
    ):
        """Should successfully transition from DRAFT to SPEC_APPROVED"""
        # Arrange
        input_dto = TransitionDemandStatusInput(
            id="dem_test123456", new_status=DemandStatus.SPEC_APPROVED
        )

        mock_demand_repo.get_by_id.return_value = sample_demand
        mock_demand_repo.update.return_value = sample_demand
        use_case = TransitionDemandStatusUseCase(mock_demand_repo)

        # Act
        result = await use_case.execute(input_dto)

        # Assert
        mock_demand_repo.get_by_id.assert_called_once_with("dem_test123456")
        mock_demand_repo.update.assert_called_once()

        updated_demand = mock_demand_repo.update.call_args[0][0]
        assert updated_demand.status == DemandStatus.SPEC_APPROVED
        assert updated_demand.updated_at is not None

    async def test_execute_demand_not_found(self, mock_demand_repo):
        """Should raise DemandNotFoundError if demand does not exist"""
        # Arrange
        input_dto = TransitionDemandStatusInput(
            id="dem_nonexistent", new_status=DemandStatus.SPEC_APPROVED
        )

        mock_demand_repo.get_by_id.return_value = None
        use_case = TransitionDemandStatusUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(DemandNotFoundError):
            await use_case.execute(input_dto)

        mock_demand_repo.update.assert_not_called()

    async def test_execute_invalid_transition_raises_error(
        self, mock_demand_repo, sample_demand
    ):
        """Should raise InvalidStatusTransitionError for invalid transitions"""
        # Arrange - Try to jump directly from DRAFT to PR_MERGED (invalid)
        input_dto = TransitionDemandStatusInput(
            id="dem_test123456", new_status=DemandStatus.PR_MERGED
        )

        mock_demand_repo.get_by_id.return_value = sample_demand
        use_case = TransitionDemandStatusUseCase(mock_demand_repo)

        # Act & Assert
        with pytest.raises(InvalidStatusTransitionError):
            await use_case.execute(input_dto)

        # Update should not be called if transition fails
        mock_demand_repo.update.assert_not_called()
