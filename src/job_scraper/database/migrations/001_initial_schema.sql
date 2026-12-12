CREATE TABLE IF NOT EXISTS jobs(
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    company TEXT,
    location TEXT,
    salary TEXT,
    working_schedule TEXT,
    employment_type TEXT,
    description TEXT,
    posted_at TEXT,
    url TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS skills(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT
);

CREATE TABLE IF NOT EXISTS job_skills(
    job_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    level TEXT,

    PRIMARY KEY (job_id, skill_id),
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);