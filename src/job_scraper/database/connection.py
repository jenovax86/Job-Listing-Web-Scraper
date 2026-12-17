import sqlite3
from dataclasses import dataclass
from pathlib import Path

from job_scraper.constants import DB_PATH, SQL_DIR


@dataclass(frozen=True)
class DatabaseConfig:
    db_path: Path = DB_PATH
    sql_dir: Path = SQL_DIR


class Database:
    def __init__(self, config: DatabaseConfig | None = None):
        self._config = config if config is not None else DatabaseConfig()

    def connect(self) -> sqlite3.Connection:
        self._config.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self._config.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

