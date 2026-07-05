"""Application configuration."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "skill_trends.db"
FRONTEND_DIR = BASE_DIR / "frontend"

HOST = "127.0.0.1"
PORT = 8010

# Scraper: set False if Naukri shows captcha (browser window opens)
SCRAPER_HEADLESS = True

# Naukri search defaults
NAUKRI_BASE_URL = "https://www.naukri.com"
DEFAULT_PAGES = 5
MAX_PAGES = 20
JOBS_PER_PAGE = 20

# Analysis limits
TOP_N = 20
LEARN_NEXT_N = 10
TOP_COMBINATIONS = 15
