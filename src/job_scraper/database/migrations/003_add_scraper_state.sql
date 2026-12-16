CREATE TABLE IF NOT EXISTS scraper_state(
    id INTEGER PRIMARY KEY CHECK (id= 1),
    last_completed_page INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO scraper_state (
    id,
    last_completed_page
) VALUES (1, 0);