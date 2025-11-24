"""
Get Project Use Case

IAD-8: Use Cases + DTOs
"""

from src.application.dtos.project_dtos import ProjectOutput
from src.application.interfaces.i_project_repository import IProjectRepository
from src.domain.exceptions import ProjectNotFoundError


class GetProjectUseCase:
    """
    Use Case for retrieving a Project by ID.

    Business Rules:
    - Project must exist
    - Returns complete project data
    """

    def __init__(self, project_repository: IProjectRepository):
        """
        Initialize use case with required dependencies.

        Args:
            project_repository: Repository interface for Project persistence
        """
        self._project_repo = project_repository

    async def execute(self, project_id: str) -> ProjectOutput:
        """
        Execute the use case to get a project by ID.

        Steps:
        1. Retrieve project from repository
        2. Raise error if not found
        3. Return output DTO

        Args:
            project_id: ID of the project to retrieve

        Returns:
            ProjectOutput with project data

        Raises:
            ProjectNotFoundError: If project does not exist
        """
        # 1. Retrieve project from repository
        project = await self._project_repo.get_by_id(project_id)

        # 2. Raise error if not found
        if project is None:
            raise ProjectNotFoundError(project_id)

        # 3. Return output DTO
        return ProjectOutput.from_entity(project)
