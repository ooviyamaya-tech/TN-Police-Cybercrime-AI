"""Authentication endpoints."""
from fastapi import APIRouter, Depends, HTTPException

from ..database import db, utc_now
from ..deps import get_current_user
from ..models import LoginRequest, LoginResponse, UserOut
from ..services.auth import create_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (body.username.strip().lower(),)).fetchone()
    if not row or not verify_password(body.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    user = dict(row)
    token = create_token({"uid": user["id"], "username": user["username"], "role": user["role"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {k: user[k] for k in ("id", "username", "full_name", "role", "badge_id", "station")},
    }


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
    return {k: user[k] for k in ("id", "username", "full_name", "role", "badge_id", "station")}


@router.get("/demo-accounts")
def demo_accounts():
    """Demo credentials for the hackathon prototype (fictional accounts only)."""
    return {
        "accounts": [
            {"username": "inspector", "password": "Police@2026", "role": "Investigating Officer", "name": "Inspector K. Arun Kumar"},
            {"username": "admin", "password": "Admin@2026", "role": "Supervisor / Approver", "name": "DSP Meenakshi Sundaram"},
        ]
    }
