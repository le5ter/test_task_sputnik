import io

import pytest
from fastapi import UploadFile
from starlette.datastructures import Headers

from src.core.exceptions import NotFoundError, ValidationError
from src.repositories.file_repository import FileRepository
from src.services.file_service import FileService


def make_upload(content: bytes, filename: str = "test.txt") -> UploadFile:
    return UploadFile(
        file=io.BytesIO(content),
        filename=filename,
        headers=Headers({"content-type": "text/plain"}),
    )


@pytest.mark.asyncio
async def test_create_file(db_session, storage):
    service = FileService(FileRepository(db_session), storage)
    file_item = await service.create_file("My file", make_upload(b"content"))

    assert file_item.title == "My file"
    assert file_item.size == 7
    assert storage.exists(file_item.stored_name)


@pytest.mark.asyncio
async def test_create_empty_file_raises(db_session, storage):
    service = FileService(FileRepository(db_session), storage)

    with pytest.raises(ValidationError):
        await service.create_file("Empty", make_upload(b""))


@pytest.mark.asyncio
async def test_delete_file_removes_from_disk(db_session, storage):
    service = FileService(FileRepository(db_session), storage)
    file_item = await service.create_file("Delete me", make_upload(b"data"))
    stored_name = file_item.stored_name

    await service.delete_file(file_item.id)

    assert not storage.exists(stored_name)
    with pytest.raises(NotFoundError):
        await service.get_file(file_item.id)
