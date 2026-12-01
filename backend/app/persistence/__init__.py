from pathlib import Path

from app.config.settings import get_settings
from app.persistence.database import Database


def initialize_database(path: Path | None = None) -> Database:
    target = path or get_settings().database_path
    database = Database(target)
    database.initialize()
    return database