"""Complaint registration, AI analysis, evidence upload and officer review."""
import os
import uuid
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from ..config import UPLOAD_DIR
from ..database import db, dumps, loads, utc_now
from ..deps import get_current_user
from ..models import ReviewRequest
from ..services.agent_graph import run_investigation

router = APIRouter(prefix="/api/complaints", tags=["Complaints"])

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".txt"}
MAX_SIZE = 10 * 1024 * 1024


def next_case_id(conn) -> str:
    row = conn.execute("SELECT COUNT(*) AS n FROM complaints").fetchone()
    return f"TN-CYB-2026-{row['n'] + 1:04d}"


def serialize_complaint(row) -> dict[str, Any]:
    d = dict(row)
    d["entities"] = loads(d.pop("entities_json", "{}"), {})
    d["evidence"] = loads(d.pop("evidence_json", "[]"), [])
    d["ai_analysis"] = loads(d.pop("ai_analysis_json", "{}"), {})
    d["agent_trace"] = loads(d.pop("agent_trace_json", "[]"), [])
    d["linked_cases"] = loads(d.pop("linked_cases_json", "[]"), [])
    return d


@router.get("")
def list_complaints(
    search: str = "",
    language: str = "",
    risk: str = "",
    status: str = "",
    user: dict = Depends(get_current_user),
):
    clauses, params = [], []
    if search.strip():
        q = f"%{search.strip()}%"
        clauses.append("(case_id LIKE ? OR title LIKE ? OR description LIKE ? OR complainant_name LIKE ? OR district LIKE ?)")
        params += [q] * 5
    if language and language != "All":
        clauses.append("language = ?")
        params.append(language)
    if risk and risk != "All":
        clauses.append("risk_level = ?")
        params.append(risk)
    if status and status != "All":
        clauses.append("status = ?")
        params.append(status)
    where = "WHERE " + " AND ".join(clauses) if clauses else ""
    with db() as conn:
        rows = conn.execute(
            f"SELECT * FROM complaints {where} ORDER BY id DESC", params
        ).fetchall()
    return {"complaints": [serialize_complaint(r) for r in rows], "total": len(rows)}


@router.get("/{case_id}")
def get_complaint(case_id: str, user: dict = Depends(get_current_user)):
    with db() as conn:
        row = conn.execute("SELECT * FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Case not found")
        transactions = conn.execute(
            "SELECT * FROM transactions WHERE complaint_id = ? OR from_account IN (SELECT json_extract(entities_json, '$.upi_ids[0]') FROM complaints WHERE case_id = ?) ORDER BY amount DESC LIMIT 20",
            (row["id"], case_id),
        ).fetchall()
        alerts = conn.execute("SELECT * FROM alerts WHERE case_id = ? ORDER BY id DESC", (case_id,)).fetchall()
    data = serialize_complaint(row)
    data["transactions"] = [dict(t) for t in transactions]
    data["alerts"] = [dict(a) for a in alerts]
    return data


@router.post("")
async def create_complaint(
    title: str = Form(...),
    description: str = Form(...),
    complainant_name: str = Form(...),
    complainant_phone: str = Form(""),
    complainant_email: str = Form(""),
    district: str = Form("Chennai"),
    language: str = Form("English"),
    category: str = Form("Auto-Detect"),
    amount_loss: float = Form(0),
    run_ai: bool = Form(True),
    files: list[UploadFile] = File(default=[]),
    user: dict = Depends(get_current_user),
):
    if len(title.strip()) < 3 or len(description.strip()) < 10:
        raise HTTPException(status_code=400, detail="Title and description are too short")

    evidence = []
    for upload in files:
        if not upload.filename:
            continue
        ext = os.path.splitext(upload.filename)[1].lower()
        if ext not in ALLOWED_EXT:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")
        content = await upload.read()
        if len(content) > MAX_SIZE:
            raise HTTPException(status_code=400, detail="File exceeds 10 MB limit")
        stored = f"{uuid.uuid4().hex}{ext}"
        path = UPLOAD_DIR / stored
        path.write_bytes(content)
        evidence.append({
            "original_name": upload.filename,
            "stored_name": stored,
            "content_type": upload.content_type or "application/octet-stream",
            "size": len(content),
        })

    with db() as conn:
        case_id = next_case_id(conn)
        now = utc_now()
        cur = conn.execute(
            """INSERT INTO complaints (
                case_id, title, description, language, complainant_name, complainant_phone, complainant_email,
                district, category, amount_loss, entities_json, evidence_json, status, risk_level, risk_score,
                assigned_officer, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '{}', ?, 'Registered', 'Pending', 0, ?, ?, ?)""",
            (
                case_id, title.strip(), description.strip(), language, complainant_name.strip(),
                complainant_phone.strip(), complainant_email.strip(), district.strip(), category,
                amount_loss, dumps(evidence), user["full_name"], now, now,
            ),
        )
        complaint_id = cur.lastrowid
        if run_ai:
            state = {
                "complaint_id": complaint_id,
                "case_id": case_id,
                "payload": {
                    "title": title.strip(),
                    "description": description.strip(),
                    "language": language,
                    "district": district.strip(),
                    "complainant_name": complainant_name.strip(),
                    "amount_loss": amount_loss,
                    "category": category,
                },
                "conn": conn,
            }
            run_investigation(state)
        row = conn.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,)).fetchone()
    return {"complaint": serialize_complaint(row), "message": "Complaint registered and analysed" if run_ai else "Complaint registered"}


@router.post("/{case_id}/analyze")
def reanalyze(case_id: str, user: dict = Depends(get_current_user)):
    with db() as conn:
        row = conn.execute("SELECT * FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Case not found")
        conn.execute("DELETE FROM alerts WHERE case_id = ?", (case_id,))
        state = {
            "complaint_id": row["id"],
            "case_id": case_id,
            "payload": {
                "title": row["title"],
                "description": row["description"],
                "language": row["language"],
                "district": row["district"],
                "complainant_name": row["complainant_name"],
                "amount_loss": row["amount_loss"],
                "category": row["category"],
            },
            "conn": conn,
        }
        run_investigation(state)
        updated = conn.execute("SELECT * FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
    return {"complaint": serialize_complaint(updated), "message": "AI agentic analysis refreshed"}


@router.post("/{case_id}/review")
def review_complaint(case_id: str, body: ReviewRequest, user: dict = Depends(get_current_user)):
    decision = body.decision.lower()
    status_map = {"approve": "Approved", "reject": "Rejected", "investigate": "Investigating"}
    if decision not in status_map:
        raise HTTPException(status_code=400, detail="decision must be approve, reject or investigate")
    new_status = status_map[decision]
    now = utc_now()
    with db() as conn:
        row = conn.execute("SELECT id FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Case not found")
        conn.execute(
            """UPDATE complaints
               SET status = ?, review_notes = ?, reviewed_by = ?, reviewed_at = ?,
                   assigned_officer = COALESCE(?, assigned_officer), updated_at = ?
               WHERE case_id = ?""",
            (new_status, body.notes.strip(), user["full_name"], now, body.assigned_officer, now, case_id),
        )
        if decision in ("approve", "reject"):
            conn.execute("UPDATE alerts SET status = 'Resolved' WHERE case_id = ?", (case_id,))
        updated = conn.execute("SELECT * FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
    return {"complaint": serialize_complaint(updated), "message": f"Case {new_status.lower()} by {user['full_name']}"}


@router.get("/{case_id}/evidence/{stored_name}")
def get_evidence(case_id: str, stored_name: str):
    path = UPLOAD_DIR / stored_name
    if not path.exists() or ".." in stored_name:
        raise HTTPException(status_code=404, detail="Evidence file not found")
    return FileResponse(path)
