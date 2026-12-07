CREATE TABLE IF NOT EXISTS jobs(
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT NOT NULL,
    job_days TEXT NOT NULL,
    salary TEXT NOT NULL,
    skill_description NOT NULL
)