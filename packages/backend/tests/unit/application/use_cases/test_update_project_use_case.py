"""
Unit tests for UpdateProjectUseCase

IAD-8: Use Cases + DTOs
"""

import pytest
from datetime import datetime

from src.application.use_cases.update_project_use_case import UpdateProjectUseCase
from src.application.dtos.project_dtos import UpdateProjectInput
from src.domain.exceptions import ProjectNotFoundError, InvalidContextBudgetError


@pytest.mark.asyncio
class TestUpdateProjectUseCase:
    """Test suite for UpdateProjectUseCase"""

    async def test_execute_success_full_update(self, mock_project_repo, sample_project):
        """Should successfully update all fields"""
        # Arrange
        input_dto = UpdateProjectInput(
            id="proj_test123456",
            name="Updated Name",
            description="Updated Description",
            context_budget_max_tokens=300000,
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        result = await use_case.execute(input_dto)

        # Assert
        mock_project_repo.get_by_id.assert_called_once_with("proj_test123456")
        mock_project_repo.update.assert_called_once()

        # Verify entity was updated
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.name == "Updated Name"
        assert updated_project.description == "Updated Description"
        assert updated_project.context_budget.max_tokens == 300000
        assert updated_project.updated_at is not None

    async def test_execute_partial_update_name_only(
        self, mock_project_repo, sample_project
    ):
        """Should update only name when other fields are None"""
        # Arrange
        input_dto = UpdateProjectInput(
            id="proj_test123456",
            name="Updated Name",
            # description and budget are None (not updated)
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.name == "Updated Name"
        # Description and budget unchanged
        assert updated_project.description == "Test Description"
        assert updated_project.context_budget.max_tokens == 200000

    async def test_execute_partial_update_description_only(
        self, mock_project_repo, sample_project
    ):
        """Should update only description"""
        # Arrange
        input_dto = UpdateProjectInput(
            id="proj_test123456", description="Updated Description"
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.description == "Updated Description"
        assert updated_project.name == "Test Project"  # Unchanged

    async def test_execute_partial_update_budget_only(
        self, mock_project_repo, sample_project
    ):
        """Should update only budget"""
        # Arrange
        input_dto = UpdateProjectInput(
            id="proj_test123456", context_budget_max_tokens=100000
        )

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.context_budget.max_tokens == 100000
        assert updated_project.context_budget.used_tokens == 0  # Preserved
        assert updated_project.name == "Test Project"  # Unchanged

    async def test_execute_project_not_found(self, mock_project_repo):
        """Should raise ProjectNotFoundError if project does not exist"""
        # Arrange
        input_dto = UpdateProjectInput(id="proj_nonexistent", name="Updated")

        mock_project_repo.get_by_id.return_value = None
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ProjectNotFoundError) as exc_info:
            await use_case.execute(input_dto)

        assert exc_info.value.project_id == "proj_nonexistent"
        mock_project_repo.update.assert_not_called()

    async def test_execute_empty_name_raises_error(self, mock_project_repo, sample_project):
        """Should raise ValueError if name is empty"""
        # Arrange
        input_dto = UpdateProjectInput(id="proj_test123456", name="")

        mock_project_repo.get_by_id.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="name cannot be empty"):
            await use_case.execute(input_dto)

        mock_project_repo.update.assert_not_called()

    async def test_execute_whitespace_name_raises_error(
        self, mock_project_repo, sample_project
    ):
        """Should raise ValueError if name is only whitespace"""
        # Arrange
        input_dto = UpdateProjectInput(id="proj_test123456", name="   ")

        mock_project_repo.get_by_id.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="name cannot be empty"):
            await use_case.execute(input_dto)

        mock_project_repo.update.assert_not_called()

    async def test_execute_invalid_budget_raises_error(
        self, mock_project_repo, sample_project
    ):
        """Should raise InvalidContextBudgetError if budget <= 0"""
        # Arrange
        input_dto = UpdateProjectInput(
            id="proj_test123456", context_budget_max_tokens=0
        )

        mock_project_repo.get_by_id.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(InvalidContextBudgetError, match="must be > 0"):
            await use_case.execute(input_dto)

        mock_project_repo.update.assert_not_called()

    async def test_execute_trims_name_whitespace(
        self, mock_project_repo, sample_project
    ):
        """Should trim whitespace from name"""
        # Arrange
        input_dto = UpdateProjectInput(id="proj_test123456", name="  Updated Name  ")

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.name == "Updated Name"  # Trimmed

    async def test_execute_updates_timestamp(self, mock_project_repo, sample_project):
        """Should update the updated_at timestamp"""
        # Arrange
        input_dto = UpdateProjectInput(id="proj_test123456", name="Updated")

        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.update.return_value = sample_project
        use_case = UpdateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        updated_project = mock_project_repo.update.call_args[0][0]
        assert updated_project.updated_at is not None
        assert updated_project.updated_at > sample_project.created_at
