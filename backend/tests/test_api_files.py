import pytest


@pytest.mark.asyncio
async def test_create_file(client):
    response = await client.post(
        "/files",
        data={"title": "Test file"},
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test file"
    assert data["processing_status"] == "uploaded"
    assert data["original_name"] == "test.txt"
    assert data["size"] == 11


@pytest.mark.asyncio
async def test_create_empty_file_fails(client):
    response = await client.post(
        "/files",
        data={"title": "Empty"},
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_list_files_pagination(client):
    for index in range(3):
        await client.post(
            "/files",
            data={"title": f"File {index}"},
            files={"file": (f"file{index}.txt", b"content", "text/plain")},
        )

    response = await client.get("/files?limit=2&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert body["limit"] == 2
    assert body["offset"] == 0
    assert len(body["items"]) == 2

    response = await client.get("/files?limit=2&offset=2")
    body = response.json()
    assert len(body["items"]) == 1


@pytest.mark.asyncio
async def test_get_file_not_found(client):
    response = await client.get("/files/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_file(client):
    create = await client.post(
        "/files",
        data={"title": "Original"},
        files={"file": ("test.txt", b"content", "text/plain")},
    )
    file_id = create.json()["id"]

    response = await client.patch(
        f"/files/{file_id}",
        json={"title": "Updated title"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


@pytest.mark.asyncio
async def test_delete_file_with_alerts(client, db_session):
    from src.models.alert import Alert

    create = await client.post(
        "/files",
        data={"title": "To delete"},
        files={"file": ("delete.txt", b"content", "text/plain")},
    )
    file_id = create.json()["id"]

    db_session.add(Alert(file_id=file_id, level="info", message="test alert"))
    await db_session.commit()

    response = await client.delete(f"/files/{file_id}")
    assert response.status_code == 204

    get_response = await client.get(f"/files/{file_id}")
    assert get_response.status_code == 404

    alerts = await client.get("/alerts")
    alert_file_ids = [item["file_id"] for item in alerts.json()["items"]]
    assert file_id not in alert_file_ids


@pytest.mark.asyncio
async def test_pagination_validation(client):
    response = await client.get("/files?limit=0")
    assert response.status_code == 422
