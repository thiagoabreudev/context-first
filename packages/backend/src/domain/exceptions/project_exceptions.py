"""
Project Domain Exceptions

IAD-8: Use Cases + DTOs
"""

from .base import DomainException


class ProjectNotFoundError(DomainException):
    """Projeto não encontrado"""

    def __init__(self, project_id: str):
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


class InvalidContextBudgetError(DomainException):
    """Budget de contexto inválido"""

    def __init__(self, message: str):
        super().__init__(message)


class InsufficientContextBudgetError(DomainException):
    """Budget de contexto insuficiente"""

    def __init__(self, required: int, available: int):
        super().__init__(
            f"Insufficient context budget. Required: {required}, Available: {available}"
        )
        self.required = required
        self.available = available


class ContextBudgetExceededError(DomainException):
    """Orçamento de contexto excedido"""

    def __init__(self, message: str):
        super().__init__(message)
