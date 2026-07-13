from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.file import StoredFile


class FileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_paginated(self, limit: int, offset: int) -> tuple[list[StoredFile], int]:
        total_result = await self.session.execute(
            select(func.count()).select_from(StoredFile)
        )
        total = total_result.scalar_one()
        result = await self.session.execute(
            select(StoredFile)
            .order_by(StoredFile.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(result.scalars().all()), total

    async def get_by_id(self, file_id: str) -> StoredFile | None:
        return await self.session.get(StoredFile, file_id)

    async def add(self, file_item: StoredFile) -> StoredFile:
        self.session.add(file_item)
        await self.session.commit()
        await self.session.refresh(file_item)
        return file_item

    async def update(self, file_item: StoredFile) -> StoredFile:
        await self.session.commit()
        await self.session.refresh(file_item)
        return file_item

    async def delete(self, file_item: StoredFile) -> None:
        await self.session.delete(file_item)
        await self.session.commit()
