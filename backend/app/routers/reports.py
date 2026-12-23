"""Investigation report generation and PDF download."""
from fastapi import APIRouter, Depends, HTTPException, Response

from ..database import db, utc_now
from ..deps import get_current_user
from ..services.pdf_service import generate_report_pdf
from .complaints import serialize_complaint

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _build_pdf(conn, case_id: str, generated_by: str, report_no: str) -> bytes:
    row = conn.execute("SELECT * FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Case not found")
    complaint = serialize_complaint(row)
    txns = conn.execute("SELECT * FROM transactions WHERE complaint_id = ? ORDER BY amount DESC", (row["id"],)).fetchall()
    alerts = conn.execute("SELECT * FROM alerts WHERE case_id = ? ORDER BY id DESC", (case_id,)).fetchall()
    return generate_report_pdf(complaint, [dict(t) for t in txns], [dict(a) for a in alerts], 1, generated_by, report_no)


def _pdf_response(content: bytes, filename: str) -> Response:
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/history")
def history(user: dict = Depends(get_current_user)):
    with db() as conn:
        rows = conn.execute("SELECT * FROM reports ORDER BY id DESC LIMIT 100").fetchall()
    return {"reports": [dict(r) for r in rows]}


@router.post("/generate/{case_id}")
def generate_report(case_id: str, user: dict = Depends(get_current_user)):
    with db() as conn:
        exists = conn.execute("SELECT id FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
        if not exists:
            raise HTTPException(status_code=404, detail="Case not found")
        count = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0] + 1
        report_no = f"TN-RPT-2026-{count:04d}"
        pdf = _build_pdf(conn, case_id, user["full_name"], report_no)
        conn.execute(
            """INSERT INTO reports (report_no, complaint_id, case_id, generated_by, summary, generated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (report_no, exists["id"], case_id, user["full_name"], f"Agentic investigation report for {case_id}", utc_now()),
        )
    return _pdf_response(pdf, f"{report_no}_{case_id}.pdf")


@router.get("/download/{report_no}")
def download_report(report_no: str, user: dict = Depends(get_current_user)):
    with db() as conn:
        row = conn.execute("SELECT * FROM reports WHERE report_no = ?", (report_no,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Report not found")
        pdf = _build_pdf(conn, row["case_id"], row["generated_by"], row["report_no"])
    return _pdf_response(pdf, f"{report_no}_{row['case_id']}.pdf")
