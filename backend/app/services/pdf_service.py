"""Professional investigation report PDF generator (ReportLab)."""
import io
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0B213F")
NAVY_DARK = colors.HexColor("#071427")
BLUE = colors.HexColor("#2563EB")
CYAN = colors.HexColor("#0284C7")
LIGHT = colors.HexColor("#EFF6FF")
MUTED = colors.HexColor("#475569")
RED = colors.HexColor("#DC2626")
AMBER = colors.HexColor("#D97706")
GREEN = colors.HexColor("#059669")


def _styles():
    ss = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("T", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=17, textColor=colors.white, leading=21, alignment=TA_LEFT),
        "subtitle": ParagraphStyle("ST", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, textColor=colors.HexColor("#BFDBFE"), leading=13),
        "h2": ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, textColor=NAVY, spaceBefore=11, spaceAfter=5),
        "body": ParagraphStyle("B", parent=ss["Normal"], fontName="Helvetica", fontSize=9.2, textColor=colors.HexColor("#1E293B"), leading=13.2, alignment=TA_LEFT),
        "small": ParagraphStyle("S", parent=ss["Normal"], fontName="Helvetica", fontSize=8.2, textColor=MUTED, leading=11),
        "cell": ParagraphStyle("C", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, textColor=colors.HexColor("#1E293B"), leading=11.5),
        "cellb": ParagraphStyle("CB", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=NAVY, leading=11.5),
    }


def _section_header(text: str, s: dict) -> list:
    return [
        Paragraph(text, s["h2"]),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=6),
    ]


def _kv_table(rows: list[tuple[str, str]], s: dict, widths=(42 * mm, 128 * mm)) -> Table:
    data = [[Paragraph(k, s["cellb"]), Paragraph(str(v), s["cell"])] for k, v in rows]
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def _simple_table(headers: list[str], rows: list[list[str]], s: dict, widths: list[float]) -> Table:
    data = [[Paragraph(h, ParagraphStyle("TH", parent=s["cellb"], textColor=colors.white)) for h in headers]]
    data += [[Paragraph(str(c), s["cell"]) for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def generate_report_pdf(complaint: Any, transactions: list, alerts: list, reports_total: int, generated_by: str, report_no: str) -> bytes:
    s = _styles()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title=f"TN Police Investigation Report - {complaint['case_id']}",
        author="Tamil Nadu Police Cyber Crime Investigation Unit",
    )

    def decorate(canvas, doc_obj):
        canvas.saveState()
        canvas.setFillColor(NAVY_DARK)
        canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, stroke=0, fill=1)
        canvas.setFillColor(colors.HexColor("#94A3B8"))
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(17 * mm, 9 * mm, "CONFIDENTIAL | Tamil Nadu Police - Cyber Crime Investigation Unit | TN Police Hackathon 2026")
        canvas.drawRightString(A4[0] - 17 * mm, 9 * mm, f"Page {doc_obj.page}")
        canvas.restoreState()

    story = []
    # Header band
    header = Table(
        [[Paragraph("TAMIL NADU POLICE", s["title"])],
         [Paragraph("CYBER CRIME INVESTIGATION UNIT &bull; AGENTIC CASE REPORT", s["subtitle"])]],
        colWidths=[176 * mm],
    )
    header.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TOPPADDING", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(header)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(f"Report No: <b>{report_no}</b> &nbsp;|&nbsp; Generated: {complaint['updated_at']} &nbsp;|&nbsp; Officer: {generated_by}", s["small"]))
    story.append(Spacer(1, 3 * mm))

    risk_color = RED if complaint["risk_level"] == "High" else (AMBER if complaint["risk_level"] == "Medium" else GREEN)
    story += _section_header("1. Case Overview", s)
    story.append(_kv_table([
        ("Case ID", complaint["case_id"]),
        ("Title", complaint["title"]),
        ("Complainant", f"{complaint['complainant_name']} ({complaint['complainant_phone'] or 'N/A'})"),
        ("District", complaint["district"]),
        ("Complaint Language", complaint["language"]),
        ("Category", complaint["category"]),
        ("Reported Loss", f"INR {float(complaint['amount_loss'] or 0):,.2f}"),
        ("Risk Assessment", f"<font color='{risk_color.hexval()}'><b>{complaint['risk_level']}</b></font> ({complaint['risk_score']}/100)"),
        ("Status", complaint["status"]),
        ("Assigned Officer", complaint["assigned_officer"] or "Unassigned"),
        ("Fraud Cluster", complaint["cluster_id"] or "Unclustered"),
        ("Evidence Files", str(len(complaint.get("evidence", [])))),
    ], s))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>Complaint Narrative:</b>", s["body"]))
    story.append(Paragraph(complaint["description"].replace("\n", "<br/>"), s["body"]))

    analysis = complaint.get("ai_analysis") or {}
    story += _section_header("2. AI Forensic Analysis", s)
    story.append(Paragraph(f"<b>Analysis Engine:</b> {analysis.get('engine', 'N/A')} &nbsp;|&nbsp; <b>Confidence:</b> {analysis.get('confidence', 0):.0%}", s["body"]))
    story.append(Spacer(1, 1.5 * mm))
    story.append(Paragraph(f"<b>Summary:</b> {analysis.get('summary', complaint.get('ai_summary', ''))}", s["body"]))
    story.append(Spacer(1, 1.5 * mm))
    story.append(Paragraph(f"<b>Modus Operandi:</b> {analysis.get('modus_operandi', 'Not determined')}", s["body"]))
    if analysis.get("indicators"):
        story.append(Spacer(1, 1.5 * mm))
        story.append(Paragraph("<b>Key Indicators:</b>", s["body"]))
        for ind in analysis["indicators"][:8]:
            story.append(Paragraph(f"&bull; {ind}", s["body"]))
    if analysis.get("recommended_actions"):
        story.append(Spacer(1, 1.5 * mm))
        story.append(Paragraph("<b>Recommended Investigation Actions:</b>", s["body"]))
        for i, act in enumerate(analysis["recommended_actions"][:6], 1):
            story.append(Paragraph(f"{i}. {act}", s["body"]))

    story += _section_header("3. Linked Cases & Network Correlation", s)
    linked = complaint.get("linked_cases") or []
    if linked:
        rows = [[m["case_id"], m.get("title", "")[:55], ", ".join(m.get("shared_indicators", [])[:3]), m.get("strength", "")] for m in linked]
        story.append(_simple_table(["Linked Case", "Title", "Shared Indicators", "Strength"], rows, s, [30 * mm, 62 * mm, 66 * mm, 18 * mm]))
    else:
        story.append(Paragraph("No shared digital identifiers detected with other registered complaints.", s["body"]))

    story += _section_header("4. Suspicious Money Transactions", s)
    if transactions:
        rows = [[t["txn_ref"], t["from_account"], t["to_account"], f"INR {t['amount']:,.0f}", t["channel"], t["flag_reason"] or t["risk_level"]] for t in transactions]
        story.append(_simple_table(["Txn Ref", "From Account", "To Account", "Amount", "Channel", "Flag Reason"], rows, s, [29 * mm, 31 * mm, 31 * mm, 25 * mm, 16 * mm, 44 * mm]))
    else:
        story.append(Paragraph("No flagged money-trail transactions recorded for this case.", s["body"]))

    story += _section_header("5. Risk Alerts", s)
    if alerts:
        rows = [[a["severity"], a["title"], a["description"], a["status"]] for a in alerts]
        story.append(_simple_table(["Severity", "Alert", "Details", "Status"], rows, s, [18 * mm, 45 * mm, 95 * mm, 18 * mm]))
    else:
        story.append(Paragraph("No active alerts.", s["body"]))

    story += _section_header("6. Agentic Workflow Audit Trail", s)
    trace = complaint.get("agent_trace") or []
    if trace:
        rows = [[t["timestamp"], t["agent"], t["action"], t["result"][:90]] for t in trace]
        story.append(_simple_table(["Time", "Agent", "Action", "Outcome"], rows, s, [22 * mm, 36 * mm, 42 * mm, 76 * mm]))

    story += _section_header("7. Officer Review & Approval", s)
    story.append(_kv_table([
        ("Review Decision", complaint.get("status", "Pending Review")),
        ("Reviewed By", complaint.get("reviewed_by") or "Awaiting officer action"),
        ("Reviewed At", complaint.get("reviewed_at") or "-"),
        ("Review Notes", complaint.get("review_notes") or "No remarks recorded."),
    ], s))
    story.append(Spacer(1, 8 * mm))
    sig = Table(
        [[Paragraph("___________________________<br/><font size=8>Investigating Officer</font>", s["body"]),
          Paragraph("___________________________<br/><font size=8>Superintendent of Police / Approver</font>", s["body"])]],
        colWidths=[88 * mm, 88 * mm],
    )
    sig.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 4)]))
    story.append(sig)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "This document is generated by the AI-Powered Agentic Cybercrime Investigation System for hackathon demonstration. "
        "All complaint data is fictional. Legal reference: Information Technology Act, 2000 (Sections 66C, 66D) & Bharatiya Nyaya Sanhita.",
        s["small"],
    ))

    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    return buf.getvalue()
