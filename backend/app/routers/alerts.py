"""Risk alerts endpoints (High, Medium, Low)."""
from fastapi import APIRouter, Depends, HTTPException

from ..database import db, utc_now
from ..deps import get_current_user
from ..models import AlertUpdate

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("")
def list_alerts(
    severity: str = "",
    status: str = "",
    user: dict = Depends(get_current_user),
):
    clauses, params = [], []
    if severity and severity != "All":
        clauses.append("severity = ?")
        params.append(severity)
    if status and status != "All":
        clauses.append("status = ?")
        params.append(status)
    where = "WHERE " + " AND ".join(clauses) if clauses else ""
    with db() as conn:
        rows = conn.execute(f"SELECT * FROM alerts {where} ORDER BY CASE severity WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END, id DESC", params).fetchall()
    return {"alerts": [dict(r) for r in rows], "total": len(rows)}


@router.patch("/{alert_id}")
def update_alert(alert_id: int, body: AlertUpdate, user: dict = Depends(get_current_user)):
    if body.status not in ("Open", "Acknowledged", "Resolved"):
        raise HTTPException(status_code=400, detail="Invalid status")
    with db() as conn:
        row = conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Alert not found")
        conn.execute("UPDATE alerts SET status = ? WHERE id = ?", (body.status, alert_id))
        updated = conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
    return {"alert": dict(updated), "message": f"Alert marked {body.status}"}
