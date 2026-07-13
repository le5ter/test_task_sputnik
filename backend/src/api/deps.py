from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import get_session
from src.repositories.alert_repository import AlertRepository
from src.repositories.file_repository import FileRepository
from src.services.alert_service import AlertService
from src.services.file_service import FileService
from src.storage.local import LocalFileStorage


async def get_file_service(session: Annotated[AsyncSession, Depends(get_session)]) -> FileService:
    return FileService(FileRepository(session), LocalFileStorage())


async def get_alert_service(session: Annotated[AsyncSession, Depends(get_session)]) -> AlertService:
    return AlertService(AlertRepository(session))
