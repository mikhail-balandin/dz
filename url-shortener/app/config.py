import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "urls.db"))
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
SHORT_ID_LENGTH = int(os.getenv("SHORT_ID_LENGTH", "8"))
