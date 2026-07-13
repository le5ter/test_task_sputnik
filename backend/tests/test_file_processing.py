import pytest

from src.models.file import StoredFile
from src.tasks.file_processing import _scan_file_for_threats, _send_file_alert


@pytest.mark.asyncio
async def test_scan_clean_file(db_session, storage, patch_task_session):
    patch_task_session()

    file_item = StoredFile(
        id="11111111-1111-1111-1111-111111111111",
        title="Doc",
        original_name="doc.txt",
        stored_name="11111111-1111-1111-1111-111111111111.txt",
        mime_type="text/plain",
        size=100,
        processing_status="uploaded",
    )
    db_session.add(file_item)
    await db_session.commit()
    storage.save(file_item.stored_name, b"hello")

    await _scan_file_for_threats(file_item.id)

    await db_session.refresh(file_item)
    assert file_item.processing_status == "processing"
    assert file_item.scan_status == "clean"
    assert file_item.requires_attention is False


@pytest.mark.asyncio
async def test_scan_suspicious_extension(db_session, patch_task_session):
    patch_task_session()

    file_item = StoredFile(
        id="22222222-2222-2222-2222-222222222222",
        title="Bad",
        original_name="virus.exe",
        stored_name="22222222-2222-2222-2222-222222222222.exe",
        mime_type="application/octet-stream",
        size=100,
        processing_status="uploaded",
    )
    db_session.add(file_item)
    await db_session.commit()

    await _scan_file_for_threats(file_item.id)

    await db_session.refresh(file_item)
    assert file_item.scan_status == "suspicious"
    assert file_item.requires_attention is True


@pytest.mark.asyncio
async def test_send_file_alert_creates_info_alert(db_session, patch_task_session):
    patch_task_session()

    file_item = StoredFile(
        id="33333333-3333-3333-3333-333333333333",
        title="Processed",
        original_name="doc.txt",
        stored_name="33333333-3333-3333-3333-333333333333.txt",
        mime_type="text/plain",
        size=10,
        processing_status="processed",
        scan_status="clean",
        requires_attention=False,
    )
    db_session.add(file_item)
    await db_session.commit()

    await _send_file_alert(file_item.id)

    from sqlalchemy import select

    from src.models.alert import Alert

    result = await db_session.execute(
        select(Alert).where(Alert.file_id == file_item.id)
    )
    alert = result.scalar_one()
    assert alert.level == "info"
    assert alert.message == "File processed successfully"
