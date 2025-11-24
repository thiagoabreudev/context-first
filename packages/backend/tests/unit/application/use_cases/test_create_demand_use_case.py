"""
Unit tests for CreateDemandUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.create_demand_use_case import CreateDemandUseCase
from src.application.dtos.demand_dtos import CreateDemandInput
from src.domain.value_objects.demand_status import DemandStatus
from src.domain.exceptions import ProjectNotFoundError


@pytest.mark.asyncio
class TestCreateDemandUseCase:
    """Test suite for CreateDemandUseCase"""

    async def test_execute_success(
        self, mock_demand_repo, mock_project_repo, sample_project, sample_demand
    ):
        """Should successfully create a demand with valid input"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_test123456",
            title="Test Demand",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_demand_repo.create.return_value = sample_demand
        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act
        result = await use_case.execute(input_dto)

        # Assert
        assert result.title == "Test Demand"
        assert result.description == "Test Description"
        assert result.owner_id == "user_123"
        assert result.project_id == "proj_test123456"
        assert result.status == DemandStatus.DRAFT.value

        # Verify repositories were called
        mock_project_repo.get_by_id.assert_called_once_with("proj_test123456")
        mock_demand_repo.create.assert_called_once()

        # Verify ID was generated (starts with "dem_")
        created_demand = mock_demand_repo.create.call_args[0][0]
        assert created_demand.id.startswith("dem_")
        assert len(created_demand.id) == 16
        assert created_demand.status == DemandStatus.DRAFT

    async def test_execute_title_empty_raises_error(
        self, mock_demand_repo, mock_project_repo
    ):
        """Should raise ValueError if title is empty"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_test123456",
            title="",
            description="Test Description",
            owner_id="user_123",
        )

        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="title cannot be empty"):
            await use_case.execute(input_dto)

        # Verify repositories were never called
        mock_project_repo.get_by_id.assert_not_called()
        mock_demand_repo.create.assert_not_called()

    async def test_execute_title_whitespace_raises_error(
        self, mock_demand_repo, mock_project_repo
    ):
        """Should raise ValueError if title is only whitespace"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_test123456",
            title="   ",
            description="Test Description",
            owner_id="user_123",
        )

        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="title cannot be empty"):
            await use_case.execute(input_dto)

        mock_demand_repo.create.assert_not_called()

    async def test_execute_project_not_found_raises_error(
        self, mock_demand_repo, mock_project_repo
    ):
        """Should raise ProjectNotFoundError if parent project does not exist"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_nonexistent",
            title="Test Demand",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.get_by_id.return_value = None
        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act & Assert
        with pytest.raises(ProjectNotFoundError) as exc_info:
            await use_case.execute(input_dto)

        assert exc_info.value.project_id == "proj_nonexistent"

        # Verify demand was not created
        mock_demand_repo.create.assert_not_called()

    async def test_execute_trims_title_whitespace(
        self, mock_demand_repo, mock_project_repo, sample_project, sample_demand
    ):
        """Should trim whitespace from title"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_test123456",
            title="  Test Demand  ",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_demand_repo.create.return_value = sample_demand
        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        created_demand = mock_demand_repo.create.call_args[0][0]
        assert created_demand.title == "Test Demand"  # Trimmed

    async def test_execute_generates_unique_ids(
        self, mock_demand_repo, mock_project_repo, sample_project, sample_demand
    ):
        """Should generate unique IDs for multiple demands"""
        # Arrange
        input_dto = CreateDemandInput(
            project_id="proj_test123456",
            title="Test Demand",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_demand_repo.create.return_value = sample_demand
        use_case = CreateDemandUseCase(mock_demand_repo, mock_project_repo)

        # Act - Create multiple demands
        await use_case.execute(input_dto)
        await use_case.execute(input_dto)
        await use_case.execute(input_dto)

        # Assert - All IDs should be different
        calls = mock_demand_repo.create.call_args_list
        ids = [call[0][0].id for call in calls]

        assert len(ids) == 3
        assert len(set(ids)) == 3  # All unique
