import sqlite3
from contextlib import closing

from src.job_scraper.constants import SQL_DIR
from src.job_scraper.database.connection import Database



class MigrationError(Exception):
    """"""


class MigrationRunner:
    def __init__(self, database: Database | None = None):
        self._database = database or Database()

    def _get_migrations(self) -> list:
        migrations = []
        for path in SQL_DIR.glob("*.sql"):
            version, separator, name = path.stem.partition("_")
            if not separator or not version.isdigit() or not name:
                raise MigrationError(f"invalid migration: {name}")
            migrations.append((int(version), path))

        migrations = sorted(migrations, key=lambda m: m[0])
        versions = [version for version, _ in migrations]
        if len(versions) != len(set(versions)):
            raise MigrationError(f"duplicate migrations: {versions}")
        return migrations

    def _create_migration_table(self, connection) -> None:
        connection.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version INTEGER PRIMARY KEY,
                        applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                """)
        connection.commit()

    def _is_applied(self, connection, version: int) -> bool:
        result = connection.execute("""
            SELECT 1 FROM schema_migrations WHERE version = ?
        """, (version,), ).fetchone()
        return result is not None

    def _apply_migration(self, connection, version: int, path) -> None:
        sql = path.read_text(encoding="utf-8")
        try:
            connection.executescript(f"""
                            BEGIN IMMEDIATE;

                            {sql}

                            INSERT INTO schema_migrations (version)
                            VALUES ({version});

                            COMMIT;
                        """)
        except sqlite3.Error as error:
            if connection.in_transaction():
                connection.rollback()

            raise MigrationError(
                f"Failed to apply migration: {path.name}"
            ) from error

    def migrate(self):
        migrations = self._get_migrations()
        for version, path in migrations:
            with closing(self._database.connect()) as connection:
                self._create_migration_table(connection)
                for version, path in migrations:
                    if self._is_applied(connection, version):
                        continue
                    self._apply_migration(connection, version, path)
                    print(f"Applied migration: {path.name}")

            print("Database migrations completed.")


def main():
    migration = MigrationRunner()
    migration.migrate()

if __name__ == "__main__":
    main()
