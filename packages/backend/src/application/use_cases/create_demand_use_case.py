"""
Create Demand Use Case

IAD-8: Use Cases + DTOs
"""

from src.application.dtos.demand_dtos import CreateDemandInput, DemandOutput
from src.application.interfaces.i_project_repository import IProjectRepository
from src.application.interfaces.i_demand_repository import IDemandRepository
from src.domain.entities.demand import Demand
from src.domain.value_objects.demand_status import DemandStatus
from src.domain.value_objects import generate_demand_id
from src.domain.exceptions import ProjectNotFoundError


class CreateDemandUseCase:
    """
    Use Case for creating a new Demand.

    Business Rules:
    - Parent project must exist
    - Demand starts in DRAFT status
    - Demand does NOT have its own context_budget (uses Project budget)
    - Title cannot be empty
    """

    def __init__(
        self,
        demand_repository: IDemandRepository,
        project_repository: IProjectRepository,
    ):
        """
        Initialize use case with required dependencies.

        Args:
            demand_repository: Repository interface for Demand persistence
            project_repository: Repository interface for Project validation
        """
        self._demand_repo = demand_repository
        self._project_repo = project_repository

    async def execute(self, input_dto: CreateDemandInput) -> DemandOutput:
        """
        Execute the use case to create a new demand.

        Steps:
        1. Validate input (title, project exists)
        2. Generate unique ID
        3. Create Demand domain entity (status=DRAFT)
        4. Persist via repository
        5. Return output DTO

        Args:
            input_dto: Input data for demand creation

        Returns:
            DemandOutput with created demand data

        Raises:
            ProjectNotFoundError: If parent project does not exist
            ValueError: If title is empty
        """
        # 1. Validate input
        if not input_dto.title or not input_dto.title.strip():
            raise ValueError("Demand title cannot be empty")

        # Verify project exists
        project = await self._project_repo.get_by_id(input_dto.project_id)
        if project is None:
            raise ProjectNotFoundError(input_dto.project_id)

        # 2. Generate unique ID
        demand_id = generate_demand_id()

        # 3. Create Demand domain entity (status=DRAFT)
        demand = Demand(
            id=demand_id,
            project_id=input_dto.project_id,
            title=input_dto.title.strip(),
            description=input_dto.description,
            owner_id=input_dto.owner_id,
            status=DemandStatus.DRAFT,
        )

        # 4. Persist via repository
        created_demand = await self._demand_repo.create(demand)

        # 5. Return output DTO
        return DemandOutput.from_entity(created_demand)
