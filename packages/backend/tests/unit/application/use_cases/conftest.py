"""
Fixtures for Use Case unit tests.

IAD-8: Use Cases + DTOs
"""

from datetime import datetime
from unittest.mock import AsyncMock

import pytest

from src.domain.entities.project import Project
from src.domain.entities.demand import Demand
from src.domain.value_objects.context_budget import ContextBudget
from src.domain.value_objects.demand_status import DemandStatus


@pytest.fixture
def mock_project_repo():
    """Mock IProjectRepository for testing."""
    return AsyncMock()


@pytest.fixture
def mock_demand_repo():
    """Mock IDemandRepository for testing."""
    return AsyncMock()


@pytest.fixture
def sample_project():
    """Sample Project entity for testing."""
    return Project(
        id="proj_test123456",
        name="Test Project",
        description="Test Description",
        owner_id="user_123",
        context_budget=ContextBudget(max_tokens=200000, used_tokens=0),
        created_at=datetime(2025, 1, 1, 12, 0, 0),
        updated_at=None,
    )


@pytest.fixture
def sample_demand():
    """Sample Demand entity for testing."""
    return Demand(
        id="dem_test123456",
        project_id="proj_test123456",
        title="Test Demand",
        description="Test Description",
        owner_id="user_123",
        status=DemandStatus.DRAFT,
        created_at=datetime(2025, 1, 1, 12, 0, 0),
        updated_at=None,
    )
