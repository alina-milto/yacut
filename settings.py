"""Application settings read from environment variables."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Flask configuration."""

    SECRET_KEY = os.getenv('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URI', f'sqlite:///{BASE_DIR / "db.sqlite3"}'
    )
    DISK_TOKEN = os.getenv('DISK_TOKEN')


config = Config()
