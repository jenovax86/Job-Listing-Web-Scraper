import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from constants import DB_PATH, SQL_DIR


@dataclass(frozen=True)
class DatabaseConfig:
    db_path: Path = DB_PATH
    sql_dir: Path = SQL_DIR


class Database:
    def __init__(self, config: DatabaseConfig | None = None):
        self._config = config if config is not None else DatabaseConfig()

    def _load_sql(self, path: Path) -> str:
        sql_path = self._config.sql_dir / path
        return sql_path.read_text(encoding="utf-8")

    def connect(self) -> sqlite3.Connection:
        self._config.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self._config.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self) -> None:
        with closing(self.connect()) as connection:
            connection.executescript(self._load_sql("schema.sql"))
