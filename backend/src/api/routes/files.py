from typing import Annotated
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette import status

from src.api.deps import get_file_service
from src.core.exceptions import DomainError, NotFoundError, ValidationError
from src.schemas.file import FileItem, FileUpdate
from src.services.file_service import FileService
from src.tasks.file_processing import scan_file_for_threats

router = APIRouter(prefix="/files", tags=["files"])


def _handle_domain_error(exc: DomainError) -> HTTPException:
    if isinstance(exc, NotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{exc.entity} not found"
        )
    if isinstance(exc, ValidationError):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=exc.message
        )

    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=str(exc)
    )


@router.get("", response_model=list[FileItem])
async def list_files(service: Annotated[FileService, Depends(get_file_service)]):
    return await service.list_files()


@router.post("", response_model=FileItem, status_code=201)
async def create_file(
    service: Annotated[FileService, Depends(get_file_service)],
    title: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        file_item = await service.create_file(title=title, upload_file=file)
    except DomainError as exc:
        raise _handle_domain_error(exc) from exc

    scan_file_for_threats.delay(file_item.id)
    return file_item


@router.get("/{file_id}", response_model=FileItem)
async def get_file(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)]
):
    try:
        return await service.get_file(file_id)
    except DomainError as exc:
        raise _handle_domain_error(exc) from exc


@router.patch("/{file_id}", response_model=FileItem)
async def update_file(
    file_id: str,
    payload: FileUpdate,
    service: Annotated[FileService, Depends(get_file_service)]
):
    try:
        return await service.update_file(file_id=file_id, title=payload.title)
    except DomainError as exc:
        raise _handle_domain_error(exc) from exc


@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)]
):
    try:
        file_item = await service.get_file(file_id)
        stored_path = service.get_download_path(file_item)
    except DomainError as exc:
        raise _handle_domain_error(exc) from exc

    return FileResponse(
        path=stored_path,
        media_type=file_item.mime_type,
        filename=file_item.original_name
    )


@router.delete("/{file_id}", status_code=204)
async def delete_file(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)]
):
    try:
        await service.delete_file(file_id)
    except DomainError as exc:
        raise _handle_domain_error(exc) from exc
