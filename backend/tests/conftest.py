import os
from collections.abc import AsyncGenerator, Callable
from unittest.mock import MagicMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_DB", "test")
os.environ.setdefault("PGPORT", "5432")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

from src.api.deps import get_alert_service, get_file_service
from src.app import app
from src.db.base import Base
from src.db.session import get_session
from src.repositories.alert_repository import AlertRepository
from src.repositories.file_repository import FileRepository
from src.services.alert_service import AlertService
from src.services.file_service import FileService
from src.storage.local import LocalFileStorage


def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


@pytest.fixture
async def db_engine():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    event.listen(engine.sync_engine, "connect", _enable_sqlite_foreign_keys)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    session_maker = async_sessionmaker(db_engine, expire_on_commit=False)
    async with session_maker() as session:
        yield session


@pytest.fixture
def storage(tmp_path):
    base_dir = tmp_path / "files"
    base_dir.mkdir(parents=True, exist_ok=True)
    return LocalFileStorage(base_dir=base_dir)


@pytest.fixture
async def client(db_session, storage, monkeypatch) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    async def override_get_file_service() -> FileService:
        return FileService(FileRepository(db_session), storage)

    async def override_get_alert_service() -> AlertService:
        return AlertService(AlertRepository(db_session))

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_file_service] = override_get_file_service
    app.dependency_overrides[get_alert_service] = override_get_alert_service

    monkeypatch.setattr(
        "src.api.routes.files.enqueue_file_processing",
        MagicMock(),
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def patch_task_session(db_session, monkeypatch) -> Callable[[], None]:
    class FakeAsyncSessionMaker:
        def __call__(self):
            return _SessionContext(db_session)

    class _SessionContext:
        def __init__(self, session: AsyncSession):
            self._session = session

        async def __aenter__(self) -> AsyncSession:
            return self._session

        async def __aexit__(self, *_args) -> None:
            return None

    def _apply() -> None:
        monkeypatch.setattr(
            "src.tasks.file_processing.async_session_maker",
            FakeAsyncSessionMaker(),
        )

    return _apply
