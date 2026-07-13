from src.repositories.alert_repository import AlertRepository


class AlertService:
    def __init__(self, repo: AlertRepository):
        self.repo = repo

    async def list_alerts(self) -> list:
        return await self.repo.list_all()
