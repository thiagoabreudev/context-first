"""
Unit tests for DeleteProjectUseCase

IAD-8: Use Cases + DTOs
"""

import pytest

from src.application.use_cases.delete_project_use_case import DeleteProjectUseCase
from src.domain.exceptions import ProjectNotFoundError


@pytest.mark.asyncio
class TestDeleteProjectUseCase:
    """Test suite for DeleteProjectUseCase"""

    async def test_execute_success(self, mock_project_repo, sample_project):
        """Should successfully delete an existing project"""
        # Arrange
        mock_project_repo.get_by_id.return_value = sample_project
        mock_project_repo.delete.return_value = None
        use_case = DeleteProjectUseCase(mock_project_repo)

        # Act
        result = await use_case.execute("proj_test123456")

        # Assert
        assert result is None  # Delete returns None
        mock_project_repo.get_by_id.assert_called_once_with("proj_test123456")
        mock_project_repo.delete.assert_called_once_with("proj_test123456")

    async def test_execute_project_not_found(self, mock_project_repo):
        """Should raise ProjectNotFoundError if project does not exist"""
        # Arrange
        mock_project_repo.get_by_id.return_value = None
        use_case = DeleteProjectUseCase(mock_project_repo)

        # Act & Assert
        with pytest.raises(ProjectNotFoundError) as exc_info:
            await use_case.execute("proj_nonexistent")

        assert exc_info.value.project_id == "proj_nonexistent"

        # Verify delete was not called
        mock_project_repo.delete.assert_not_called()
