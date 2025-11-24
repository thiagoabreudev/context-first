"""
Demand Domain Exceptions

IAD-8: Use Cases + DTOs
"""

from .base import DomainException


class DemandNotFoundError(DomainException):
    """Demand não encontrada"""

    def __init__(self, demand_id: str):
        super().__init__(f"Demand not found: {demand_id}")
        self.demand_id = demand_id


class InvalidStatusTransitionError(DomainException):
    """Transição de status inválida"""

    def __init__(self, from_status: str, to_status: str):
        super().__init__(
            f"Invalid status transition from {from_status} to {to_status}"
        )
        self.from_status = from_status
        self.to_status = to_status


class DemandAlreadyCompletedError(DomainException):
    """Demand já finalizada"""

    def __init__(self, demand_id: str):
        super().__init__(f"Demand {demand_id} is already completed and cannot be modified")
        self.demand_id = demand_id
