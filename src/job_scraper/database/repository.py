from contextlib import closing
from sqlite3 import Connection

from job_scraper.database.connection import Database
from job_scraper.models import Job, SkillRequirement


class Repository:
    def __init__(self, database: Database):
        self._database = database or Database()

    def _insert_jobs(self, connection, jobs: list[Job]) -> None:
        query = """
                INSERT OR IGNORE INTO jobs ( 
                        title, company, location, salary, working_schedule, employment_type,  description, posted_at, url) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ;
                """
        values = [
            (
                job.title,
                job.company,
                job.location,
                job.salary,
                job.working_schedule,
                job.employment_type,
                job.description,
                job.posted_at,
                job.url,
            )
            for job in jobs
        ]
        connection.executemany(query, values)

    def save_jobs_in_each_page(self, page_number: int, jobs: list[Job]) -> None:
        if not jobs:
            raise ValueError(f"Cannot save empty page: {page_number}")

        with closing(self._database.connect()) as connection:
            with connection:
                self._insert_jobs(connection, jobs)
                connection.execute(
                    """
                        INSERT OR IGNORE INTO scraper_state(id, last_completed_page) 
                        VALUES(1, ?)
                        ON CONFLICT
                        DO UPDATE SET last_completed_page = EXCLUDED.last_completed_page
                    """, (page_number,)
                )

    def get_last_completed_page(self) -> int:
        with closing(self._database.connect()) as connection:
            result = connection.execute(
                """
                    SELECT last_completed_page FROM scraper_state WHERE id = 1;
                """
            ).fetchone()

        return result[0] if result else 0

    def list_jobs(self):
        with closing(self._database.connect()) as connection:
            return connection.execute(
                """
                SELECT id, title, company, location, salary, working_schedule, employment_type, description, posted_at, url
                FROM jobs
                """
            ).fetchall()

    def _get_job_id(
            self,
            connection: Connection,
            url: str,
    ) -> int:

        row = connection.execute(
            """
            SELECT id
            FROM jobs
            WHERE url = ?
            """,
            (url,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Job not found: {url}")

        return row[0]

    def _get_or_create_skill(
            self,
            connection: Connection,
            name: str,
    ) -> int:

        connection.execute(
            """
            INSERT INTO skills (name)
            VALUES (?)

            ON CONFLICT(name) DO NOTHING
            """,
            (name,),
        )

        row = connection.execute(
            """
            SELECT id
            FROM skills
            WHERE name = ?
            """,
            (name,),
        ).fetchone()

        return row[0]

    def _save_job_skills(self, connection: Connection,
                        job_id: int,
                        skills: list[SkillRequirement]) -> None:
        job_skills = []
        for skill in skills:
            skill_id = self._get_job_id(connection, skill.name)
            job_skills.append(job_id,skill_id, skill.level)

        connection.executemany(
            """
                INSERT INTO job_skills (job_id, skill_id, level) VALUES (?, ?, ?) ON CONFLICT(job_id, skill_id) DO UPDATE SET level = EXCLUDED.level
            """,
            job_skills,
        )

    def update_job_details(self, job: Job) -> None:
        with closing(self._database.connect()) as connection:
            with connection:
                job_id = self._get_job_id(connection, job.url)
                connection.execute("""
                    UPDATE jobs
                    SET 
                    salary = ?,
                    description = ?,
                    working_schedule = ?,
                    employment_type = ?,
                    details_scrapped_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (job.salary, job.description, job.working_schedule, job.employment_type, job_id),)
                self._save_job_skills(connection, job_id, job.skills)

    def get_pending_jobs(self) -> list[Job]:
        query = """
            SELECT
                title,
                url,
                company,
                location,
                posted_at
            FROM jobs
            WHERE details_scrapped_at IS NULL
            ORDER BY id
        """

        with closing(self._database.connect()) as connection:
            rows = connection.execute(query).fetchall()

        return [Job(**dict(row)) for row in rows]

