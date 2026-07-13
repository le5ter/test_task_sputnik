from src.repositories.alert_repository import AlertRepository
from src.models.alert import Alert


class AlertService:
    def __init__(self, repo: AlertRepository):
        self.repo = repo

    async def list_alerts(self, limit: int, offset: int) -> tuple[list[Alert], int]:
        return await self.repo.list_paginated(limit=limit, offset=offset)
