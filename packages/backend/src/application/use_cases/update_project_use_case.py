"""
Update Project Use Case

IAD-8: Use Cases + DTOs
"""

from datetime import datetime

from src.application.dtos.project_dtos import UpdateProjectInput, ProjectOutput
from src.application.interfaces.i_project_repository import IProjectRepository
from src.domain.value_objects.context_budget import ContextBudget
from src.domain.exceptions import ProjectNotFoundError, InvalidContextBudgetError


class UpdateProjectUseCase:
    """
    Use Case for updating an existing Project.

    Business Rules:
    - Project must exist
    - Supports partial updates (optional fields)
    - Name cannot be empty if provided
    - Budget max_tokens must be > 0 if provided
    - MVP: Allows reducing budget even if used_tokens > new max_tokens (validation deferred to Phase 2)
    """

    def __init__(self, project_repository: IProjectRepository):
        """
        Initialize use case with required dependencies.

        Args:
            project_repository: Repository interface for Project persistence
        """
        self._project_repo = project_repository

    async def execute(self, input_dto: UpdateProjectInput) -> ProjectOutput:
        """
        Execute the use case to update an existing project.

        Steps:
        1. Retrieve existing project
        2. Raise error if not found
        3. Validate and apply partial updates
        4. Update timestamp
        5. Persist changes
        6. Return output DTO

        Args:
            input_dto: Input data with fields to update (partial)

        Returns:
            ProjectOutput with updated project data

        Raises:
            ProjectNotFoundError: If project does not exist
            InvalidContextBudgetError: If budget max_tokens <= 0
            ValueError: If name is empty
        """
        # 1. Retrieve existing project
        project = await self._project_repo.get_by_id(input_dto.id)

        # 2. Raise error if not found
        if project is None:
            raise ProjectNotFoundError(input_dto.id)

        # 3. Validate and apply partial updates

        # Update name if provided
        if input_dto.name is not None:
            if not input_dto.name.strip():
                raise ValueError("Project name cannot be empty")
            project.name = input_dto.name.strip()

        # Update description if provided
        if input_dto.description is not None:
            project.description = input_dto.description

        # Update context budget if provided
        if input_dto.context_budget_max_tokens is not None:
            if input_dto.context_budget_max_tokens <= 0:
                raise InvalidContextBudgetError(
                    f"Budget max_tokens must be > 0, got: {input_dto.context_budget_max_tokens}"
                )

            # MVP: Allow reducing budget (no validation against used_tokens)
            # Phase 2: Add validation to prevent reducing below used_tokens
            project.context_budget = ContextBudget(
                max_tokens=input_dto.context_budget_max_tokens,
                used_tokens=project.context_budget.used_tokens,
            )

        # 4. Update timestamp
        project.updated_at = datetime.utcnow()

        # 5. Persist changes
        updated_project = await self._project_repo.update(project)

        # 6. Return output DTO
        return ProjectOutput.from_entity(updated_project)
