"""
Metaspec Domain Exceptions

IAD-8: Use Cases + DTOs
"""

from .base import DomainException


class MetaspecNotFoundError(DomainException):
    """Metaspec não encontrada"""

    def __init__(self, metaspec_id: str):
        super().__init__(f"Metaspec not found: {metaspec_id}")
        self.metaspec_id = metaspec_id


class InvalidMetaspecError(DomainException):
    """Metaspec inválida"""

    def __init__(self, message: str):
        super().__init__(message)
