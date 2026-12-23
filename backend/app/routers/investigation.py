"""Dashboard statistics, NetworkX graph, connections and suspicious transactions."""
from collections import Counter
from typing import Any

from fastapi import APIRouter, Depends

from ..database import db, loads
from ..deps import get_current_user
from ..services.graph_service import build_investigation_graph

router = APIRouter(prefix="/api/investigation", tags=["Investigation"])


@router.get("/stats")
def stats(user: dict = Depends(get_current_user)):
    with db() as conn:
        complaints = conn.execute("SELECT * FROM complaints").fetchall()
        alerts = conn.execute("SELECT * FROM alerts").fetchall()
        txns = conn.execute("SELECT * FROM transactions").fetchall()
        reports = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    total = len(complaints)
    risk_counts = Counter(c["risk_level"] for c in complaints)
    status_counts = Counter(c["status"] for c in complaints)
    lang_counts = Counter(c["language"] for c in complaints)
    cat_counts = Counter(c["category"] for c in complaints)
    district_counts = Counter(c["district"] for c in complaints)
    investigated = sum(1 for c in complaints if c["status"] in ("Investigating", "Approved", "Rejected"))
    high_risk = risk_counts["High"]
    return {
        "total_complaints": total,
        "investigated_cases": investigated,
        "high_risk_cases": high_risk,
        "pending_review": status_counts["Pending Review"],
        "approved_cases": status_counts["Approved"],
        "open_alerts": sum(1 for a in alerts if a["status"] == "Open"),
        "high_alerts": sum(1 for a in alerts if a["severity"] == "High"),
        "flagged_transactions": len(txns),
        "suspicious_amount": round(sum(t["amount"] for t in txns), 2),
        "total_loss": round(sum(float(c["amount_loss"] or 0) for c in complaints), 2),
        "reports_generated": reports,
        "risk_breakdown": {k: risk_counts.get(k, 0) for k in ("High", "Medium", "Low", "Pending")},
        "status_breakdown": dict(status_counts),
        "language_breakdown": dict(lang_counts),
        "category_breakdown": dict(cat_counts.most_common(6)),
        "district_breakdown": dict(district_counts.most_common(6)),
        "recent_cases": [
            {
                "case_id": c["case_id"], "title": c["title"], "language": c["language"],
                "risk_level": c["risk_level"], "risk_score": c["risk_score"],
                "status": c["status"], "district": c["district"],
                "amount_loss": c["amount_loss"], "created_at": c["created_at"],
            }
            for c in complaints[::-1][:6]
        ],
    }


@router.get("/graph")
def graph(user: dict = Depends(get_current_user)):
    with db() as conn:
        return build_investigation_graph(conn)


@router.get("/connections")
def connections(user: dict = Depends(get_current_user)):
    with db() as conn:
        g = build_investigation_graph(conn)
        rows = conn.execute("SELECT case_id, title, risk_level, status, district, cluster_id FROM complaints").fetchall()
    case_lookup = {r["case_id"]: dict(r) for r in rows}
    enriched = []
    for link in g["case_links"]:
        item = dict(link)
        item["case_a_info"] = case_lookup.get(link["case_a"], {})
        item["case_b_info"] = case_lookup.get(link["case_b"], {})
        enriched.append(item)
    return {
        "connections": enriched,
        "clusters": g["clusters"],
        "stats": g["stats"],
        "entity_labels": g["entity_labels"],
    }


@router.get("/transactions")
def transactions(user: dict = Depends(get_current_user)):
    with db() as conn:
        rows = conn.execute(
            """SELECT t.*, c.case_id, c.title AS case_title, c.risk_level AS case_risk
               FROM transactions t LEFT JOIN complaints c ON c.id = t.complaint_id
               ORDER BY t.amount DESC"""
        ).fetchall()
        complaints = conn.execute("SELECT case_id, title, entities_json FROM complaints").fetchall()
    # Link transactions to cases sharing their from/to account identifiers
    entity_to_cases: dict[str, list[str]] = {}
    for c in complaints:
        ents = loads(c["entities_json"], {})
        for vals in ents.values():
            for v in vals or []:
                entity_to_cases.setdefault(str(v).lower(), []).append(c["case_id"])
    out = []
    for r in rows:
        d = dict(r)
        src = d["from_account"].lower()
        dst = d["to_account"].lower()
        d["linked_cases"] = sorted(set(entity_to_cases.get(src, []) + entity_to_cases.get(dst, [])))
        if d["case_id"] and d["case_id"] not in d["linked_cases"]:
            d["linked_cases"].append(d["case_id"])
        out.append(d)
    top_accounts = Counter()
    for r in out:
        top_accounts[r["to_account"]] += r["amount"]
    return {
        "transactions": out,
        "total_amount": round(sum(r["amount"] for r in out), 2),
        "top_destinations": [
            {"account": k, "received": round(v, 2), "txn_count": sum(1 for r in out if r["to_account"] == k)}
            for k, v in top_accounts.most_common(6)
        ],
    }
