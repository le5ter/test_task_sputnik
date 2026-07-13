import pytest


@pytest.mark.asyncio
async def test_list_alerts_empty(client):
    response = await client.get("/alerts")
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0


@pytest.mark.asyncio
async def test_list_alerts_pagination(client, db_session):
    from src.models.alert import Alert

    for index in range(5):
        create = await client.post(
            "/files",
            data={"title": f"File {index}"},
            files={"file": (f"file{index}.txt", b"content", "text/plain")},
        )
        file_id = create.json()["id"]
        db_session.add(
            Alert(file_id=file_id, level="info", message=f"Alert {index}")
        )
    await db_session.commit()

    response = await client.get("/alerts?limit=2&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
