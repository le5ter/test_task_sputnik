import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from src.core.exceptions import NotFoundError, ValidationError
from src.models.file import StoredFile
from src.repositories.file_repository import FileRepository
from src.storage.local import LocalFileStorage


class FileService:
    def __init__(self, repo: FileRepository, storage: LocalFileStorage):
        self.repo = repo
        self.storage = storage

    async def list_files(self, limit: int, offset: int) -> tuple[list[StoredFile], int]:
        return await self.repo.list_paginated(limit=limit, offset=offset)

    async def get_file(self, file_id: str) -> StoredFile:
        file_item = await self.repo.get_by_id(file_id)
        if not file_item:
            raise NotFoundError("File", file_id)
        return file_item

    async def create_file(self, title: str, upload_file: UploadFile) -> StoredFile:
        content = await upload_file.read()
        if not content:
            raise ValidationError("File is empty")

        file_id = str(uuid4())
        suffix = Path(upload_file.filename or "").suffix
        stored_name = f"{file_id}{suffix}"
        self.storage.save(stored_name, content)

        file_item = StoredFile(
            id=file_id,
            title=title,
            original_name=upload_file.filename or stored_name,
            stored_name=stored_name,
            mime_type=upload_file.content_type
                      or mimetypes.guess_type(stored_name)[0]
                      or "application/octet-stream",
            size=len(content),
            processing_status="uploaded",
        )
        return await self.repo.add(file_item)

    async def update_file(self, file_id: str, title: str) -> StoredFile:
        file_item = await self.get_file(file_id)
        file_item.title = title
        return await self.repo.update(file_item)

    async def delete_file(self, file_id: str) -> None:
        file_item = await self.get_file(file_id)
        stored_name = file_item.stored_name
        await self.repo.delete(file_item)
        self.storage.delete(stored_name)

    def get_download_path(self, file_item: StoredFile) -> Path:
        path = self.storage.resolve(file_item.stored_name)
        if not path.exists():
            raise NotFoundError("Stored file", file_item.id)
        return path
