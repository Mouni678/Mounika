import os
from pathlib import Path

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 8

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
AI_MODEL = "openai/gpt-oss-120b"

DB_PATH = Path(os.getenv("DB_PATH", "kanban.db"))
STATIC_DIR = Path(__file__).parent.parent / "static"

# Hardcoded MVP credentials
VALID_USERNAME = "user"
VALID_PASSWORD = "password"
