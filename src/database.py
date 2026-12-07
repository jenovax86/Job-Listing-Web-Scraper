import sqlite3

from constants import DB_PATH, SQL_DIR


def load_sql(path: str) -> str:
    return (SQL_DIR / path).read_text(encoding="utf-8")


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    connection = connect()
    try:
        connection.executescript(
            load_sql("schema.sql")
        )
    finally:
        connection.close()
