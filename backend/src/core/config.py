import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # backend/
STORAGE_DIR = BASE_DIR / "storage" / "files"


class Settings:
    postgres_user: str = os.environ["POSTGRES_USER"]
    postgres_password: str = os.environ["POSTGRES_PASSWORD"]
    postgres_host: str = os.environ["POSTGRES_HOST"]
    postgres_port: str = os.environ.get("PGPORT", "5432")
    postgres_db: str = os.environ["POSTGRES_DB"]
    redis_url: str = os.environ.get("REDIS_URL", "redis://backend-redis:6379/0")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:"
            f"{self.postgres_password}@{self.postgres_host}:"
            f"{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
