import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'boon-coffee-yemen-2024')
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'distributor.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False