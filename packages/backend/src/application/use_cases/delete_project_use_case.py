"""
Delete Project Use Case

IAD-8: Use Cases + DTOs
"""

from src.application.interfaces.i_project_repository import IProjectRepository
from src.domain.exceptions import ProjectNotFoundError


class DeleteProjectUseCase:
    """
    Use Case for deleting a Project.

    Business Rules:
    - Project must exist
    - MVP: No cascade delete (does not delete associated demands)
    - Phase 2: Consider cascade behavior or validation
    """

    def __init__(self, project_repository: IProjectRepository):
        """
        Initialize use case with required dependencies.

        Args:
            project_repository: Repository interface for Project persistence
        """
        self._project_repo = project_repository

    async def execute(self, project_id: str) -> None:
        """
        Execute the use case to delete a project.

        Steps:
        1. Verify project exists
        2. Raise error if not found
        3. Delete via repository

        Args:
            project_id: ID of the project to delete

        Returns:
            None (successful deletion)

        Raises:
            ProjectNotFoundError: If project does not exist
        """
        # 1. Verify project exists
        project = await self._project_repo.get_by_id(project_id)

        # 2. Raise error if not found
        if project is None:
            raise ProjectNotFoundError(project_id)

        # 3. Delete via repository
        # MVP: Repository is responsible for handling any database constraints
        # Phase 2: Consider explicit cascade logic or validation here
        await self._project_repo.delete(project_id)
