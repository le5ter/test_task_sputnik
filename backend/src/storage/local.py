from pathlib import Path
from src.core.config import STORAGE_DIR


class LocalFileStorage:
    def __init__(self, base_dir: Path = STORAGE_DIR):
        self.base_dir = base_dir

    def save(self, stored_name: str, content: bytes) -> Path:
        path = self.base_dir / stored_name
        path.write_bytes(content)
        return path

    def delete(self, stored_name: str) -> None:
        path = self.base_dir / stored_name
        if path.exists():
            path.unlink()

    def resolve(self, stored_name: str) -> Path:
        return self.base_dir / stored_name

    def exists(self, stored_name: str) -> bool:
        return (self.base_dir / stored_name).exists()
