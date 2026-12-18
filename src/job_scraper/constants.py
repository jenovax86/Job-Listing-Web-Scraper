from pathlib import Path

# Path constants
PARENT_DIR = Path(__file__).resolve().parent
SQL_DIR = PARENT_DIR / "database" / "migrations"
DB_PATH = PARENT_DIR / "data" / "app.db"

# Selenium constants
WEBDRIVER_TIMEOUT = 20
PAGE_INCREMENT = 1
FIRST_PAGE = 1
PAGE_QUERY_PARAM = "page"
MAX_RETRY_ATTEMPTS = 3
SCROLL_CENTER = "center"
SCROLL_START = "start"
SCROLL_NEAREST = "nearest"