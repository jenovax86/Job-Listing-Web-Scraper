from pathlib import Path

PARENT_DIR = Path(__file__).resolve().parent
SQL_DIR = PARENT_DIR / "sql"
DB_PATH = PARENT_DIR / "data" / "app.db"