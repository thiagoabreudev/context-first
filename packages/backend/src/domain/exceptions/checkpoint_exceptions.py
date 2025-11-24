"""
Checkpoint Domain Exceptions

IAD-8: Use Cases + DTOs
"""

from .base import DomainException


class CheckpointNotFoundError(DomainException):
    """Checkpoint não encontrado"""

    def __init__(self, checkpoint_id: str):
        super().__init__(f"Checkpoint not found: {checkpoint_id}")
        self.checkpoint_id = checkpoint_id


class InvalidCheckpointError(DomainException):
    """Checkpoint inválido"""

    def __init__(self, message: str):
        super().__init__(message)
