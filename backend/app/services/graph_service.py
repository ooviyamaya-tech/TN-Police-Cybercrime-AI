"""NetworkX-powered complaint correlation, link analysis and money-trail mapping."""
from collections import defaultdict
from typing import Any

import networkx as nx

from ..database import loads

ENTITY_LABELS = {
    "phone": "Mobile Number",
    "upi": "UPI ID",
    "account": "Bank Account / Ref",
    "url": "Suspicious URL",
    "ip": "IP Address",
    "txn": "Transaction",
}

ENTITY_COLORS = {
    "case": "#38bdf8",
    "phone": "#f59e0b",
    "upi": "#a78bfa",
    "account": "#34d399",
    "url": "#fb7185",
    "ip": "#f472b6",
    "txn": "#facc15",
}


def _entity_nodes(entities: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (node_key, kind) pairs extracted from a complaint's entity map."""
    mapping = {
        "phones": "phone",
        "upi_ids": "upi",
        "accounts": "account",
        "txn_refs": "account",
        "urls": "url",
        "ip_addresses": "ip",
        "ifsc": "account",
    }
    result: list[tuple[str, str]] = []
    for field, kind in mapping.items():
        for value in entities.get(field, []) or []:
            val = str(value).strip()
            if val:
                result.append((f"{kind}:{val.lower()}", kind))
    return list(dict.fromkeys(result))


def build_investigation_graph(conn) -> dict[str, Any]:
    """Build the full case + entity + transaction graph with deterministic positions."""
    G = nx.Graph()
    complaints = conn.execute("SELECT * FROM complaints ORDER BY id").fetchall()
    transactions = conn.execute("SELECT * FROM transactions ORDER BY id").fetchall()

    entity_cases: dict[str, list[str]] = defaultdict(list)
    case_meta: dict[str, dict[str, Any]] = {}

    for row in complaints:
        case_key = f"case:{row['case_id']}"
        case_meta[case_key] = {
            "id": row["id"],
            "case_id": row["case_id"],
            "title": row["title"],
            "risk_level": row["risk_level"],
            "status": row["status"],
            "district": row["district"],
            "cluster_id": row["cluster_id"],
        }
        G.add_node(case_key, kind="case", label=row["case_id"], **case_meta[case_key])
        entities = loads(row["entities_json"], {})
        for node_key, kind in _entity_nodes(entities):
            G.add_node(node_key, kind=kind, label=node_key.split(":", 1)[1], value=node_key.split(":", 1)[1])
            G.add_edge(case_key, node_key, relation="reported_indicator", weight=2)
            entity_cases[node_key].append(row["case_id"])

    for txn in transactions:
        ref = txn["txn_ref"]
        txn_key = f"txn:{ref}"
        G.add_node(
            txn_key,
            kind="txn",
            label=ref,
            amount=txn["amount"],
            channel=txn["channel"],
            flag_reason=txn["flag_reason"],
        )
        for account_field in ("from_account", "to_account"):
            account = str(txn[account_field] or "").strip().lower()
            if account:
                acc_key = f"account:{account}"
                G.add_node(acc_key, kind="account", label=account, value=account)
                G.add_edge(txn_key, acc_key, relation="from" if account_field == "from_account" else "to", weight=3)
                for case_id in entity_cases.get(acc_key, []):
                    G.add_edge(f"case:{case_id}", acc_key, relation="reported_indicator", weight=2)
        if txn["complaint_id"]:
            c = conn.execute("SELECT case_id FROM complaints WHERE id = ?", (txn["complaint_id"],)).fetchone()
            if c:
                G.add_edge(f"case:{c['case_id']}", txn_key, relation="transaction_link", weight=4)

    # Connected components as fraud clusters
    clusters = []
    for idx, component in enumerate(sorted(nx.connected_components(G), key=len, reverse=True), start=1):
        case_ids = sorted(n for n in component if n.startswith("case:"))
        if len(case_ids) >= 2:
            clusters.append({
                "cluster_id": f"CL-{idx:02d}",
                "case_count": len(case_ids),
                "case_ids": [c.replace("case:", "") for c in case_ids],
                "node_count": len(component),
            })

    # Deterministic spring layout so the UI looks tidy and stable
    pos = nx.spring_layout(G, seed=42, iterations=80, k=0.65) if G.number_of_nodes() else {}
    xs = [p[0] for p in pos.values()] or [0.0]
    ys = [p[1] for p in pos.values()] or [0.0]
    min_x, max_x = min(xs), max(xs) or 1
    min_y, max_y = min(ys), max(ys) or 1

    def scale(pt):
        x = 60 + (pt[0] - min_x) / (max_x - min_x) * 920
        y = 50 + (pt[1] - min_y) / (max_y - min_y) * 500
        return round(x, 1), round(y, 1)

    nodes = []
    for key, data in G.nodes(data=True):
        x, y = scale(pos.get(key, (0, 0)))
        kind = data.get("kind", "account")
        nodes.append({
            "id": key,
            "kind": kind,
            "label": data.get("label", key.split(":", 1)[1]),
            "color": ENTITY_COLORS.get(kind, "#94a3b8"),
            "x": x,
            "y": y,
            "size": 22 if kind == "case" else (16 if kind == "txn" else 12),
            "degree": G.degree(key),
            "meta": {k: v for k, v in data.items() if k not in ("kind", "label")},
        })

    links = [
        {
            "source": u,
            "target": v,
            "relation": d.get("relation", "linked"),
            "weight": d.get("weight", 1),
        }
        for u, v, d in G.edges(data=True)
    ]

    # Case-to-case shortest paths / shared indicators
    case_links = []
    case_nodes = [n for n in G.nodes if n.startswith("case:")]
    for i, a in enumerate(case_nodes):
        for b in case_nodes[i + 1:]:
            shared = sorted(set(nx.common_neighbors(G, a, b)))
            if shared:
                try:
                    hops = nx.shortest_path_length(G, a, b)
                except nx.NetworkXNoPath:
                    hops = None
                case_links.append({
                    "case_a": a.replace("case:", ""),
                    "case_b": b.replace("case:", ""),
                    "shared_indicators": [G.nodes[n].get("label", n) for n in shared],
                    "shared_count": len(shared),
                    "hops": hops,
                    "strength": "Strong" if len(shared) >= 2 else "Moderate",
                })

    return {
        "nodes": nodes,
        "links": links,
        "clusters": clusters,
        "case_links": sorted(case_links, key=lambda x: -x["shared_count"]),
        "entity_labels": ENTITY_LABELS,
        "stats": {
            "total_nodes": G.number_of_nodes(),
            "total_edges": G.number_of_edges(),
            "linked_case_pairs": len(case_links),
            "fraud_clusters": len(clusters),
            "connected_cases": len({c for l in case_links for c in (l["case_a"], l["case_b"])}),
        },
    }


def correlate_complaint(conn, case_id: str, entities: dict[str, Any]) -> dict[str, Any]:
    """Find existing complaints sharing digital identifiers with a new complaint."""
    own_nodes = {key for key, _ in _entity_nodes(entities)}
    if not own_nodes:
        return {"linked_cases": [], "cluster_id": "", "boost": 0}

    matches: list[dict[str, Any]] = []
    rows = conn.execute("SELECT case_id, title, entities_json, risk_level, district FROM complaints WHERE case_id != ?", (case_id,)).fetchall()
    for row in rows:
        other_nodes = {key for key, _ in _entity_nodes(loads(row["entities_json"], {}))}
        shared = own_nodes & other_nodes
        if shared:
            matches.append({
                "case_id": row["case_id"],
                "title": row["title"],
                "district": row["district"],
                "risk_level": row["risk_level"],
                "shared_indicators": [s.split(":", 1)[1] for s in sorted(shared)],
                "shared_count": len(shared),
                "strength": "Strong" if len(shared) >= 2 else "Moderate",
            })
    matches.sort(key=lambda m: -m["shared_count"])
    boost = min(20, 8 * sum(m["shared_count"] for m in matches))
    return {"linked_cases": matches, "cluster_id": "", "boost": boost}


def annotate_clusters(conn) -> None:
    """Persist cluster IDs derived from the NetworkX connected components."""
    graph = build_investigation_graph(conn)
    case_to_cluster = {}
    for cluster in graph["clusters"]:
        for cid in cluster["case_ids"]:
            case_to_cluster[cid] = cluster["cluster_id"]
    for cid in case_to_cluster:
        conn.execute("UPDATE complaints SET cluster_id = ? WHERE case_id = ?", (case_to_cluster[cid], cid))
