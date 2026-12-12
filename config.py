import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Load .env from the project root (works no matter where you start python from)
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-development-key-change-before-deployment")

    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB

    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    REPORT_FOLDER = str(BASE_DIR / "reports")
    MODEL_FOLDER = str(BASE_DIR / "models")
    HISTORY_DB = str(BASE_DIR / "data" / "pixelproof.db")  # SQLite history (always works)

    IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}
    VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "mkv", "webm"}
    ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS

    # Optional MySQL (used by test_db.py / database/db.py)
    DATABASE_HOST = os.getenv("DB_HOST", "localhost")
    DATABASE_PORT = int(os.getenv("DB_PORT", "3306"))
    DATABASE_USER = os.getenv("DB_USER", "root")
    DATABASE_PASSWORD = os.getenv("DB_PASSWORD", "")
    DATABASE_NAME = os.getenv("DB_NAME", "pixelproof_ai")
