"""
Unit tests for CreateProjectUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.create_project_use_case import CreateProjectUseCase
from src.application.dtos.project_dtos import CreateProjectInput
from src.domain.exceptions import InvalidContextBudgetError


@pytest.mark.asyncio
class TestCreateProjectUseCase:
    """Test suite for CreateProjectUseCase"""

    async def test_execute_success(self, mock_project_repo, sample_project):
        """Should successfully create a project with valid input"""
        # Arrange
        input_dto = CreateProjectInput(
            name="Test Project",
            description="Test Description",
            owner_id="user_123",
            context_budget_max_tokens=200000,
        )

        mock_project_repo.create.return_value = sample_project
        use_case = CreateProjectUseCase(mock_project_repo)

        # Act
        result = await use_case.execute(input_dto)

        # Assert
        assert result.name == "Test Project"
        assert result.description == "Test Description"
        assert result.owner_id == "user_123"
        assert result.context_budget_max_tokens == 200000
        assert result.context_budget_used_tokens == 0

        # Verify repository was called once
        mock_project_repo.create.assert_called_once()

        # Verify ID was generated (starts with "proj_")
        created_project = mock_project_repo.create.call_args[0][0]
        assert created_project.id.startswith("proj_")
        assert len(created_project.id) == 17

    async def test_execute_with_default_budget(self, mock_project_repo, sample_project):
        """Should use default budget when not specified"""
        # Arrange
        input_dto = CreateProjectInput(
            name="Test Project",
            description="Test Description",
            owner_id="user_123",
            # context_budget_max_tokens defaults to 200000
        )

        mock_project_repo.create.return_value = sample_project
        use_case = CreateProjectUseCase(mock_project_repo)

        # Act
        result = await use_case.execute(input_dto)

        # Assert
        assert result.context_budget_max_tokens == 200000

        created_project = mock_project_repo.create.call_args[0][0]
        assert created_project.context_budget.max_tokens == 200000

    async def test_execute_name_empty_raises_error(self, mock_project_repo):
        """Should raise ValueError if name is empty"""
        # Arrange
        input_dto = CreateProjectInput(
            name="",
            description="Test Description",
            owner_id="user_123",
        )

        use_case = CreateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="name cannot be empty"):
            await use_case.execute(input_dto)

        # Verify repository was never called
        mock_project_repo.create.assert_not_called()

    async def test_execute_name_whitespace_raises_error(self, mock_project_repo):
        """Should raise ValueError if name is only whitespace"""
        # Arrange
        input_dto = CreateProjectInput(
            name="   ",
            description="Test Description",
            owner_id="user_123",
        )

        use_case = CreateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ValueError, match="name cannot be empty"):
            await use_case.execute(input_dto)

        mock_project_repo.create.assert_not_called()

    async def test_execute_invalid_budget_raises_error(self, mock_project_repo):
        """Should raise InvalidContextBudgetError if budget <= 0"""
        # Arrange
        input_dto = CreateProjectInput(
            name="Test Project",
            description="Test Description",
            owner_id="user_123",
            context_budget_max_tokens=0,
        )

        use_case = CreateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(InvalidContextBudgetError, match="must be > 0"):
            await use_case.execute(input_dto)

        mock_project_repo.create.assert_not_called()

    async def test_execute_negative_budget_raises_error(self, mock_project_repo):
        """Should raise InvalidContextBudgetError if budget is negative"""
        # Arrange
        input_dto = CreateProjectInput(
            name="Test Project",
            description="Test Description",
            owner_id="user_123",
            context_budget_max_tokens=-1000,
        )

        use_case = CreateProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(InvalidContextBudgetError):
            await use_case.execute(input_dto)

        mock_project_repo.create.assert_not_called()

    async def test_execute_trims_name_whitespace(self, mock_project_repo, sample_project):
        """Should trim whitespace from name"""
        # Arrange
        input_dto = CreateProjectInput(
            name="  Test Project  ",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.create.return_value = sample_project
        use_case = CreateProjectUseCase(mock_project_repo)

        # Act
        await use_case.execute(input_dto)

        # Assert
        created_project = mock_project_repo.create.call_args[0][0]
        assert created_project.name == "Test Project"  # Trimmed

    async def test_execute_generates_unique_ids(self, mock_project_repo, sample_project):
        """Should generate unique IDs for multiple projects"""
        # Arrange
        input_dto = CreateProjectInput(
            name="Test Project",
            description="Test Description",
            owner_id="user_123",
        )

        mock_project_repo.create.return_value = sample_project
        use_case = CreateProjectUseCase(mock_project_repo)

        # Act - Create multiple projects
        await use_case.execute(input_dto)
        await use_case.execute(input_dto)
        await use_case.execute(input_dto)

        # Assert - All IDs should be different
        calls = mock_project_repo.create.call_args_list
        ids = [call[0][0].id for call in calls]

        assert len(ids) == 3
        assert len(set(ids)) == 3  # All unique
