"""Pydantic request/response schemas."""
from typing import Any, Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    badge_id: str
    station: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ComplaintCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=250)
    description: str = Field(..., min_length=10, max_length=10000)
    language: str = "English"
    complainant_name: str = Field(..., min_length=2, max_length=120)
    complainant_phone: str = ""
    complainant_email: str = ""
    district: str = "Chennai"
    category: str = "Auto-Detect"
    amount_loss: float = 0
    run_ai: bool = True
    evidence: list[dict[str, Any]] = Field(default_factory=list)


class ReviewRequest(BaseModel):
    decision: str = Field(..., description="approve | reject | investigate")
    notes: str = ""
    assigned_officer: Optional[str] = None


class AlertUpdate(BaseModel):
    status: str = Field(..., description="Open | Acknowledged | Resolved")
