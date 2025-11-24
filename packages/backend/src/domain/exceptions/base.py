"""
Base Exception for Domain Layer

All domain exceptions should inherit from DomainException.

IAD-8: Use Cases + DTOs
"""


class DomainException(Exception):
    """Base exception para erros de domínio"""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
