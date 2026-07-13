from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.alert import Alert


class AlertRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_paginated(self, limit: int, offset: int) -> tuple[list[Alert], int]:
        total_result = await self.session.execute(
            select(func.count()).select_from(Alert)
        )
        total = total_result.scalar_one()

        result = await self.session.execute(
            select(Alert)
            .order_by(Alert.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(result.scalars().all()), total

    async def add(self, alert: Alert) -> Alert:
        self.session.add(alert)
        await self.session.commit()
        await self.session.refresh(alert)
        return alert
