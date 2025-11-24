"""
Domain Exceptions

All domain-level exceptions for business rule violations.

IAD-8: Use Cases + DTOs
"""

from .base import DomainException

# Project exceptions
from .project_exceptions import (
    ContextBudgetExceededError,
    InvalidContextBudgetError,
    InsufficientContextBudgetError,
    ProjectNotFoundError,
)

# Demand exceptions
from .demand_exceptions import (
    DemandAlreadyCompletedError,
    DemandNotFoundError,
    InvalidStatusTransitionError,
)

# Metaspec exceptions
from .metaspec_exceptions import (
    InvalidMetaspecError,
    MetaspecNotFoundError,
)

# Checkpoint exceptions
from .checkpoint_exceptions import (
    CheckpointNotFoundError,
    InvalidCheckpointError,
)

__all__ = [
    # Base
    "DomainException",
    # Project
    "ProjectNotFoundError",
    "InvalidContextBudgetError",
    "InsufficientContextBudgetError",
    "ContextBudgetExceededError",
    # Demand
    "DemandNotFoundError",
    "InvalidStatusTransitionError",
    "DemandAlreadyCompletedError",
    # Metaspec
    "MetaspecNotFoundError",
    "InvalidMetaspecError",
    # Checkpoint
    "CheckpointNotFoundError",
    "InvalidCheckpointError",
]
