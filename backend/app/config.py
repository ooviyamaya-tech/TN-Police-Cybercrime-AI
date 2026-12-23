"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "cybercrime.db")))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

TOKEN_SECRET = os.getenv("TOKEN_SECRET", "tn-police-hackathon-2026-dev-secret-change-in-prod")
TOKEN_TTL_HOURS = int(os.getenv("TOKEN_TTL_HOURS", "24"))

CORS_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5175,http://127.0.0.1:5175,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if o.strip()
]

APP_TITLE = "TN Police — Agentic Cybercrime Investigation System"
APP_VERSION = "1.0.0"
