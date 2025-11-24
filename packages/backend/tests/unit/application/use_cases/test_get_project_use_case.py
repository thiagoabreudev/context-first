"""
Unit tests for GetProjectUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.get_project_use_case import GetProjectUseCase
from src.domain.exceptions import ProjectNotFoundError


@pytest.mark.asyncio
class TestGetProjectUseCase:
    """Test suite for GetProjectUseCase"""

    async def test_execute_success(self, mock_project_repo, sample_project):
        """Should successfully retrieve an existing project"""
        # Arrange
        mock_project_repo.get_by_id.return_value = sample_project
        use_case = GetProjectUseCase(mock_project_repo)

        # Act
        result = await use_case.execute("proj_test123456")

        # Assert
        assert result.id == "proj_test123456"
        assert result.name == "Test Project"
        assert result.description == "Test Description"
        assert result.owner_id == "user_123"

        # Verify repository was called once with correct ID
        mock_project_repo.get_by_id.assert_called_once_with("proj_test123456")

    async def test_execute_project_not_found(self, mock_project_repo):
        """Should raise ProjectNotFoundError if project does not exist"""
        # Arrange
        mock_project_repo.get_by_id.return_value = None
        use_case = GetProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ProjectNotFoundError) as exc_info:
            await use_case.execute("proj_nonexistent")

        assert exc_info.value.project_id == "proj_nonexistent"
        mock_project_repo.get_by_id.assert_called_once_with("proj_nonexistent")
