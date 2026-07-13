class DomainError(Exception):
    """Базовое доменное исключение."""


class NotFoundError(DomainError):
    def __init__(self, entity: str, entity_id: str):
        self.entity = entity
        self.entity_id = entity_id
        super().__init__(f"{entity} not found")


class ValidationError(DomainError):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
