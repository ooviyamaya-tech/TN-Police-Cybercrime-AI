"""LangGraph agentic investigation workflow.

Agents:
  intake     -> normalise & identify language
  analysis   -> Gemini AI forensic analysis (with offline fallback)
  correlation-> NetworkX link analysis against existing cases
  alerting   -> generate High/Medium/Low risk alerts and score adjustment
  review     -> route case to officer review queue and record audit trace
"""
from datetime import datetime, timezone
from typing import Any, TypedDict

from ..database import dumps, utc_now
from .gemini_service import analyze_complaint, detect_language
from .graph_service import annotate_clusters, correlate_complaint

try:
    from langgraph.graph import END, StateGraph

    LANGGRAPH_AVAILABLE = True
except ImportError:  # pragma: no cover - optional at runtime
    LANGGRAPH_AVAILABLE = False


class InvestigationState(TypedDict, total=False):
    complaint_id: int
    case_id: str
    payload: dict[str, Any]
    analysis: dict[str, Any]
    correlation: dict[str, Any]
    alerts: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    conn: Any


def _step(trace: list[dict[str, Any]], agent: str, action: str, result: str) -> None:
    trace.append({
        "agent": agent,
        "action": action,
        "result": result,
        "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
    })


def intake_agent(state: InvestigationState) -> InvestigationState:
    payload = state["payload"]
    detected = detect_language(f"{payload.get('title', '')} {payload.get('description', '')}")
    lang = payload.get("language") or detected
    if lang == "Auto-Detect":
        lang = detected
    state["payload"]["language"] = lang
    _step(state["trace"], "Intake Agent", "Language & metadata normalisation", f"Language: {lang} | District: {payload.get('district', 'Chennai')}")
    return state


def analysis_agent(state: InvestigationState) -> InvestigationState:
    analysis = analyze_complaint(state["payload"])
    state["analysis"] = analysis
    _step(
        state["trace"],
        "Gemini Analysis Agent",
        "Forensic NLP & entity extraction",
        f"{analysis['engine']} | {analysis['category']} | Risk {analysis['risk_score']}/100 ({analysis['risk_level']})",
    )
    return state


def correlation_agent(state: InvestigationState) -> InvestigationState:
    conn = state["conn"]
    analysis = state["analysis"]
    correlation = correlate_complaint(conn, state["case_id"], analysis.get("entities", {}))
    state["correlation"] = correlation
    _step(
        state["trace"],
        "NetworkX Correlation Agent",
        "Cross-case identifier matching",
        f"{len(correlation['linked_cases'])} linked case(s) | Graph boost +{correlation['boost']}",
    )
    return state


def alerting_agent(state: InvestigationState) -> InvestigationState:
    analysis = state["analysis"]
    correlation = state["correlation"]
    score = min(99, int(analysis["risk_score"]) + correlation["boost"])
    level = "High" if score >= 70 else ("Medium" if score >= 45 else "Low")
    analysis["base_risk_score"] = analysis["risk_score"]
    analysis["risk_score"] = score
    analysis["risk_level"] = level
    analysis["graph_risk_boost"] = correlation["boost"]

    alerts: list[dict[str, Any]] = []
    case_id = state["case_id"]
    if level == "High":
        alerts.append({
            "severity": "High",
            "title": f"High-risk {analysis['category'].lower()} detected",
            "description": (
                f"{case_id} scored {score}/100 with INR {float(state['payload'].get('amount_loss') or 0):,.0f} reported loss. "
                "Immediate bank freeze and district cyber cell escalation recommended."
            ),
            "category": "Risk Score",
        })
    elif level == "Medium":
        alerts.append({
            "severity": "Medium",
            "title": f"Medium-risk pattern: {analysis['category']}",
            "description": f"{case_id} scored {score}/100. Verify extracted identifiers and monitor for repeat activity.",
            "category": "Risk Score",
        })
    else:
        alerts.append({
            "severity": "Low",
            "title": f"Low-risk complaint logged: {case_id}",
            "description": f"Preliminary score {score}/100. Standard verification and documentation required.",
            "category": "Risk Score",
        })

    if correlation["linked_cases"]:
        alerts.append({
            "severity": "High" if len(correlation["linked_cases"]) >= 2 else "Medium",
            "title": f"Linked fraud network: {len(correlation['linked_cases'])} related case(s)",
            "description": (
                f"Shared digital indicators with {', '.join(m['case_id'] for m in correlation['linked_cases'][:4])}. "
                "Possible organised mule / serial fraud cluster."
            ),
            "category": "Connection Alert",
        })

    amount = float(state["payload"].get("amount_loss") or 0)
    if amount >= 100000:
        alerts.append({
            "severity": "High",
            "title": "High-value financial loss reported",
            "description": f"INR {amount:,.2f} reported lost in {case_id}. Priority financial tracing advised.",
            "category": "Financial Alert",
        })

    state["alerts"] = alerts
    _step(state["trace"], "Alerting Agent", "Risk alert generation", f"{len(alerts)} alert(s) | Final risk {level} ({score}/100)")
    return state


def review_agent(state: InvestigationState) -> InvestigationState:
    conn = state["conn"]
    case_id = state["case_id"]
    analysis = state["analysis"]
    correlation = state["correlation"]
    trace = state["trace"]

    conn.execute(
        """UPDATE complaints
           SET category = ?, language = ?, amount_loss = ?, risk_score = ?, risk_level = ?,
               ai_summary = ?, ai_analysis_json = ?, agent_trace_json = ?,
               linked_cases_json = ?, status = ?, updated_at = ?
           WHERE case_id = ?""",
        (
            analysis["category"],
            state["payload"]["language"],
            float(state["payload"].get("amount_loss") or 0),
            analysis["risk_score"],
            analysis["risk_level"],
            analysis["summary"],
            dumps(analysis),
            dumps(trace),
            dumps(correlation["linked_cases"]),
            "Pending Review",
            utc_now(),
            case_id,
        ),
    )
    for alert in state["alerts"]:
        conn.execute(
            """INSERT INTO alerts (complaint_id, case_id, severity, title, description, category, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'Open', ?)""",
            (
                state["complaint_id"],
                case_id,
                alert["severity"],
                alert["title"],
                alert["description"],
                alert["category"],
                utc_now(),
            ),
        )
    annotate_clusters(conn)
    row = conn.execute("SELECT cluster_id FROM complaints WHERE case_id = ?", (case_id,)).fetchone()
    if row and row["cluster_id"]:
        conn.execute("UPDATE complaints SET cluster_id = ? WHERE case_id = ?", (row["cluster_id"], case_id))

    _step(trace, "Review Orchestrator", "Officer queue routing", f"Case {case_id} ready for officer approval | Cluster {row['cluster_id'] if row else '-'}")
    conn.execute(
        "UPDATE complaints SET agent_trace_json = ?, updated_at = ? WHERE case_id = ?",
        (dumps(trace), utc_now(), case_id),
    )
    state["trace"] = trace
    return state


def _build_graph():
    workflow = StateGraph(InvestigationState)
    workflow.add_node("intake", intake_agent)
    workflow.add_node("analysis", analysis_agent)
    workflow.add_node("correlation", correlation_agent)
    workflow.add_node("alerting", alerting_agent)
    workflow.add_node("review", review_agent)
    workflow.set_entry_point("intake")
    workflow.add_edge("intake", "analysis")
    workflow.add_edge("analysis", "correlation")
    workflow.add_edge("correlation", "alerting")
    workflow.add_edge("alerting", "review")
    workflow.add_edge("review", END)
    return workflow.compile()


def run_investigation(state: InvestigationState) -> InvestigationState:
    """Execute the full agentic pipeline for a complaint."""
    state["trace"] = []
    if LANGGRAPH_AVAILABLE:
        app = _build_graph()
        return app.invoke(state)
    for fn in (intake_agent, analysis_agent, correlation_agent, alerting_agent, review_agent):
        state = fn(state)
    return state
