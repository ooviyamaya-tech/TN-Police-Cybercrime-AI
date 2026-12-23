"""Fictional demo dataset for the TN Police Hackathon 2026 prototype.

All names, phone numbers, UPI IDs, bank accounts and transaction references
below are invented for demonstration only.
"""
from .database import db, dumps, utc_now
from .services.auth import hash_password
from .services.graph_service import annotate_clusters

USERS = [
    ("inspector", "Police@2026", "Inspector K. Arun Kumar", "Investigating Officer", "TN-PS-CYB-1042", "Chennai Cyber Crime Cell"),
    ("admin", "Admin@2026", "DSP Meenakshi Sundaram", "Supervisor / Approver", "TN-PS-CYB-1001", "State Cyber Crime HQ, Chennai"),
    ("constable", "Constable@2026", "Head Constable R. Priya", "Data Entry Operator", "TN-PS-CYB-2088", "Coimbatore Cyber Cell"),
]

COMPLAINTS = [
    {
        "case_id": "TN-CYB-2026-0001",
        "title": "Fake UPI QR refund scam at T. Nagar",
        "description": (
            "I ordered a shirt online for Rs. 1,499. A person claiming to be the seller called from 9876543210 and said the "
            "payment failed and asked me to scan a QR code to receive a refund. I scanned it and Rs. 24,500 was debited "
            "with UPI ref TXN882194561023. The money went to ravi.mule99@okaxis / account 50100234567890. "
            "When I asked for the refund back, he threatened me and blocked my number."
        ),
        "language": "English",
        "complainant_name": "Ananya Ramesh (Fictional)",
        "complainant_phone": "9840011223",
        "complainant_email": "ananya.r@example.invalid",
        "district": "Chennai",
        "amount_loss": 24500,
        "risk_level": "High",
        "risk_score": 84,
        "status": "Investigating",
        "category": "UPI / Payment Fraud",
        "entities": {
            "phones": ["9876543210"], "upi_ids": ["ravi.mule99@okaxis"],
            "accounts": ["50100234567890"], "txn_refs": ["TXN882194561023"],
            "urls": [], "ip_addresses": [], "amounts": [24500, 1499],
        },
        "ai_summary": "Victim lured with a fake refund QR code; INR 24,500 diverted to a mule UPI handle linked to multiple complaints.",
        "reviewed_by": "Inspector K. Arun Kumar", "reviewed_at": "2026-12-18T09:15:00+00:00",
        "review_notes": "Beneficiary account freeze request sent to bank. Correlate with TN-CYB-2026-0002.",
    },
    {
        "case_id": "TN-CYB-2026-0002",
        "title": "ஆன்லைன் ஷாப்பிங் பண மோசடி (Tamil)",
        "description": (
            "நான் ஒரு ஆன்லைன் கடையில் பொருள் ஆர்டர் செய்தேன். 9876543210 என்ற எண்ணில் அழைத்து, டெலிவரி கட்டணம் "
            "எனக்கூறி QR கோடு ஸ்கேன் செய்யச் சொன்னார்கள். Rs. 18,200 யூபிஐ மூலம் ravi.mule99@okaxis கணக்கிற்கு "
            "பணம் போய்விட்டது. UTR REF774102938471. பணம் திருப்பிச் செலுத்தப்படவில்லை, அவர் அவசரம் என்று மிரட்டினார்."
        ),
        "language": "Tamil",
        "complainant_name": "Kavitha Murugan (Fictional)",
        "complainant_phone": "9841122334",
        "complainant_email": "kavitha.m@example.invalid",
        "district": "Madurai",
        "amount_loss": 18200,
        "risk_level": "High",
        "risk_score": 81,
        "status": "Pending Review",
        "category": "UPI / Payment Fraud",
        "entities": {
            "phones": ["9876543210"], "upi_ids": ["ravi.mule99@okaxis"],
            "accounts": ["50100234567890"], "txn_refs": ["REF774102938471"],
            "urls": [], "ip_addresses": [], "amounts": [18200],
        },
        "ai_summary": "Tamil-language complaint describing the same fake delivery/QR refund pattern and the identical mule UPI handle as case 0001.",
    },
    {
        "case_id": "TN-CYB-2026-0003",
        "title": "Double-return stock trading app fraud",
        "description": (
            "A WhatsApp recruiter promised guaranteed 200% returns on an investment app. I transferred INR 1,85,000 in three "
            " instalments to UPI suresh.k@paytm and account 60110098765432. When I tried to withdraw, they demanded an extra "
            "20% 'tax' from 9123456780. Transaction refs UTR551029384712 and TXN661728394005."
        ),
        "language": "English",
        "complainant_name": "Aravindhan S. (Fictional)",
        "complainant_phone": "9842233445",
        "complainant_email": "aravindhan.s@example.invalid",
        "district": "Coimbatore",
        "amount_loss": 185000,
        "risk_level": "High",
        "risk_score": 96,
        "status": "Approved",
        "category": "Investment / Trading Scam",
        "entities": {
            "phones": ["9123456780"], "upi_ids": ["suresh.k@paytm"],
            "accounts": ["60110098765432"], "txn_refs": ["UTR551029384712", "TXN661728394005"],
            "urls": [], "ip_addresses": [], "amounts": [185000],
        },
        "ai_summary": "High-value fake trading/investment scam with multiple transfers to the same mule cluster operating across Tamil Nadu.",
        "reviewed_by": "DSP Meenakshi Sundaram", "reviewed_at": "2026-12-17T14:30:00+00:00",
        "review_notes": "Approved for FIR registration under IT Act 66D. Financial intelligence unit notified.",
    },
    {
        "case_id": "TN-CYB-2026-0004",
        "title": "Part-time task job scam - Telegram",
        "description": (
            "Telegram-la part time task velai offer vandhuchu. First 2 tasks-la Rs. 500 commission kuduthanga. "
            "Aparam subscription pannanum nu 9123456780 number-la irundhu link anuppi, Rs. 32,000 suresh.k@paytm-kku "
            "transfer pannanam solli retention amount nu kattanam. Txn TXN990123456781. Ipadi pannitta pothu than vanthadhu."
        ),
        "language": "Tanglish",
        "complainant_name": "Divya Krishnan (Fictional)",
        "complainant_phone": "9843344556",
        "complainant_email": "divya.k@example.invalid",
        "district": "Salem",
        "amount_loss": 32000,
        "risk_level": "High",
        "risk_score": 78,
        "status": "Pending Review",
        "category": "Job / Task Scam",
        "entities": {
            "phones": ["9123456780"], "upi_ids": ["suresh.k@paytm"],
            "accounts": ["60110098765432"], "txn_refs": ["TXN990123456781"],
            "urls": [], "ip_addresses": [], "amounts": [32000, 500],
        },
        "ai_summary": "Tanglish complaint reporting a classic task-based job scam; shares the phone and UPI mule identifiers of the investment scam cluster.",
    },
    {
        "case_id": "TN-CYB-2026-0005",
        "title": "Fake electricity bill payment notice",
        "description": (
            "I received an SMS saying my electricity connection will be cut today. The number 9876543210 asked me to pay "
            "Rs. 9,800 immediately via ravi.mule99@okaxis (account 50100234567890) to avoid disconnection. "
            "Payment ref TXN112233445566. Later I checked the official portal and there was no due amount."
        ),
        "language": "English",
        "complainant_name": "Mohammed Farhan (Fictional)",
        "complainant_phone": "9844455667",
        "complainant_email": "farhan.m@example.invalid",
        "district": "Tiruchirappalli",
        "amount_loss": 9800,
        "risk_level": "Medium",
        "risk_score": 66,
        "status": "Investigating",
        "category": "Impersonation / Social Engineering",
        "entities": {
            "phones": ["9876543210"], "upi_ids": ["ravi.mule99@okaxis"],
            "accounts": ["50100234567890"], "txn_refs": ["TXN112233445566"],
            "urls": [], "ip_addresses": [], "amounts": [9800],
        },
        "ai_summary": "Utility disconnection impersonation using the same phone and mule account as the T. Nagar QR refund cases.",
        "reviewed_by": "Inspector K. Arun Kumar", "reviewed_at": "2026-12-19T11:00:00+00:00",
        "review_notes": "Included in CL-01 mule account cluster. SMS headers preserved.",
    },
    {
        "case_id": "TN-CYB-2026-0006",
        "title": "బ్యాంక్ KYC ఫిషింగ్ లింక్ మోసం (Telugu)",
        "description": (
            "నా ఖాతా బ్లాక్ అవుతుందని SMS వచ్చింది. https://secure-kyc-verify.tk లింక్ క్లిక్ చేసి ఓటీపీ, కార్డు "
            "వివరాలు ఇచ్చాను. వెంటనే Rs. 42,000 డబ్బు ఖాతా నుంచి పోయింది. ఆ సైట్ ఐపీ 103.21.44.88. "
            "నాకు సహాయం చేయండి."
        ),
        "language": "Telugu",
        "complainant_name": "Sai Kiran Reddy (Fictional)",
        "complainant_phone": "9845566778",
        "complainant_email": "saikiran.r@example.invalid",
        "district": "Chennai",
        "amount_loss": 42000,
        "risk_level": "High",
        "risk_score": 88,
        "status": "Pending Review",
        "category": "Phishing / Fake KYC",
        "entities": {
            "phones": [], "upi_ids": [],
            "accounts": ["30998877665544"], "txn_refs": [],
            "urls": ["https://secure-kyc-verify.tk"], "ip_addresses": ["103.21.44.88"], "amounts": [42000],
        },
        "ai_summary": "Telugu KYC phishing complaint; credential harvesting site and hosting IP match another phishing case in the network.",
    },
    {
        "case_id": "TN-CYB-2026-0007",
        "title": "Crypto doubling scam via WhatsApp",
        "description": (
            "Unknown number 9123456780 added me to a WhatsApp group promising to double my Bitcoin investment in 24 hours. "
            "I sent Rs. 65,000 to suresh.k@paytm (ref UTR442233998877) and then they asked for more. "
            "I think this is part of a bigger racket."
        ),
        "language": "English",
        "complainant_name": "Nandhini P. (Fictional)",
        "complainant_phone": "9846677889",
        "complainant_email": "nandhini.p@example.invalid",
        "district": "Erode",
        "amount_loss": 65000,
        "risk_level": "High",
        "risk_score": 90,
        "status": "Investigating",
        "category": "Investment / Trading Scam",
        "entities": {
            "phones": ["9123456780"], "upi_ids": ["suresh.k@paytm"],
            "accounts": ["60110098765432"], "txn_refs": ["UTR442233998877"],
            "urls": [], "ip_addresses": [], "amounts": [65000],
        },
        "ai_summary": "Crypto-doubling investment fraud sharing the core mule phone/UPI of the high-value trading scam cluster.",
        "reviewed_by": "Inspector K. Arun Kumar", "reviewed_at": "2026-12-20T08:45:00+00:00",
        "review_notes": "Cluster CL-02 confirmed. Requesting call detail records for 9123456780.",
    },
    {
        "case_id": "TN-CYB-2026-0008",
        "title": "क्रिप्टो निवेश और फर्जी ऐप धोखाधड़ी (Hindi)",
        "description": (
            "मुझे एक फर्जी ट्रेडिंग ऐप डाउनलोड करने को कहा गया और तुरंत निवेश करने पर दोगुना मुनाफा का वादा किया गया। "
            "मैंने Rs. 28,000 भुगतान किया, फिर https://secure-kyc-verify.tk पर केवाईसी अपडेट कराने को कहा गया। "
            "सर्वर आईपी 103.21.44.88 है। पैसे वापस नहीं मिल रहे।"
        ),
        "language": "Hindi",
        "complainant_name": "Rohit Sharma (Fictional)",
        "complainant_phone": "9847788990",
        "complainant_email": "rohit.s@example.invalid",
        "district": "Chennai",
        "amount_loss": 28000,
        "risk_level": "High",
        "risk_score": 79,
        "status": "Pending Review",
        "category": "Investment / Trading Scam",
        "entities": {
            "phones": [], "upi_ids": [],
            "accounts": [], "txn_refs": [],
            "urls": ["https://secure-kyc-verify.tk"], "ip_addresses": ["103.21.44.88"], "amounts": [28000],
        },
        "ai_summary": "Hindi investment fraud complaint sharing the exact phishing domain and IP address with the Telugu KYC phishing case.",
    },
    {
        "case_id": "TN-CYB-2026-0009",
        "title": "Seller aaige order cancel panni refund mattum anuppanum nu maya pannittanga",
        "description": (
            "Flipkart-la irundha seller nu phone panni 9123456780-la en order cancel aagiduchu nu solli, "
            "refund-kku suresh.k@paytm-la Rs. 12,500 scan pannanam nutty paise etthukittanga. "
            "Ref TXN778899001122. Idhu rendevaru aagudhu, police idhu connect pannanum."
        ),
        "language": "Tanglish",
        "complainant_name": "Prakash Venkat (Fictional)",
        "complainant_phone": "9848899001",
        "complainant_email": "prakash.v@example.invalid",
        "district": "Vellore",
        "amount_loss": 12500,
        "risk_level": "Medium",
        "risk_score": 61,
        "status": "Registered",
        "category": "Fake E-Commerce / Delivery Fraud",
        "entities": {
            "phones": ["9123456780"], "upi_ids": ["suresh.k@paytm"],
            "accounts": ["60110098765432"], "txn_refs": ["TXN778899001122"],
            "urls": [], "ip_addresses": [], "amounts": [12500],
        },
        "ai_summary": "Tanglish e-commerce refund fraud reusing the serial fraudster's phone and collection UPI ID.",
    },
    {
        "case_id": "TN-CYB-2026-0010",
        "title": "Suspicious friend request and phishing message",
        "description": (
            "I received a Facebook friend request from a duplicate profile and a message asking for my office email and "
            "OTP for a 'verification'. I did not share anything and reported the profile. No money was lost."
        ),
        "language": "English",
        "complainant_name": "Lakshmi Narayanan (Fictional)",
        "complainant_phone": "9849900112",
        "complainant_email": "lakshmi.n@example.invalid",
        "district": "Thanjavur",
        "amount_loss": 0,
        "risk_level": "Low",
        "risk_score": 24,
        "status": "Rejected",
        "category": "Impersonation / Social Engineering",
        "entities": {"phones": [], "upi_ids": [], "accounts": [], "txn_refs": [], "urls": [], "ip_addresses": [], "amounts": []},
        "ai_summary": "Attempted social engineering with no financial loss; logged for preventive advisory and awareness.",
        "reviewed_by": "DSP Meenakshi Sundaram", "reviewed_at": "2026-12-21T16:20:00+00:00",
        "review_notes": "No financial loss. Closed with cyber hygiene advisory; keep for threat-intelligence logging.",
    },
]

TRANSACTIONS = [
    ("TXN882194561023", "9840011223@paytm", "ravi.mule99@okaxis", 24500, "UPI", "2026-12-12T10:14:00", 1, "Fake QR refund debit"),
    ("REF774102938471", "9841122334@okaxis", "ravi.mule99@okaxis", 18200, "UPI", "2026-12-13T15:42:00", 1, "Delivery fee QR scam"),
    ("TXN112233445566", "9844455667@phonepe", "ravi.mule99@okaxis", 9800, "UPI", "2026-12-14T09:05:00", 1, "Impersonated electricity bill"),
    ("MULE-OUT-4401", "ravi.mule99@okaxis", "50100234567890", 52500, "IMPS", "2026-12-14T18:30:00", 1, "Aggregation into mule bank account"),
    ("MULE-OUT-4402", "50100234567890", "60110098765432", 51000, "NEFT", "2026-12-15T07:12:00", 1, "Layer-2 laundering hop to master mule"),
    ("UTR551029384712", "9842233445@okhdfcbank", "suresh.k@paytm", 120000, "UPI", "2026-12-15T11:20:00", 1, "Fake trading app deposit"),
    ("TXN661728394005", "9842233445@okhdfcbank", "suresh.k@paytm", 65000, "UPI", "2026-12-16T11:25:00", 1, "Fake trading app deposit"),
    ("TXN990123456781", "9843344556@phonepe", "suresh.k@paytm", 32000, "UPI", "2026-12-16T14:08:00", 1, "Task scam retention fee"),
    ("UTR442233998877", "9846677889@ybl", "suresh.k@paytm", 65000, "UPI", "2026-12-17T13:50:00", 1, "Crypto doubling promise"),
    ("TXN778899001122", "9848899001@paytm", "suresh.k@paytm", 12500, "UPI", "2026-12-18T16:33:00", 1, "Fake order refund"),
    ("MULE-OUT-5510", "suresh.k@paytm", "60110098765432", 294500, "IMPS", "2026-12-19T05:40:00", 1, "Bulk sweep to mule bank account"),
    ("MULE-OUT-5511", "60110098765432", "30998877665544", 140000, "NEFT", "2026-12-19T21:15:00", 1, "Layer-3 transfer to phishing-linked account"),
    ("PHISH-DEBIT-9901", "30998877665544", "90112233445566", 42000, "IMPS", "2026-12-18T19:02:00", 1, "KYC phishing credential misuse"),
]


def seed_database(force: bool = False) -> None:
    """Populate fictional demo data if the database is empty (or force=True)."""
    with db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
        if count > 0 and not force:
            return
        if force:
            for table in ("reports", "alerts", "transactions", "complaints", "users"):
                conn.execute(f"DELETE FROM {table}")

        now = utc_now()
        for username, password, full_name, role, badge, station in USERS:
            conn.execute(
                """INSERT INTO users (username, password_hash, full_name, role, badge_id, station, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (username, hash_password(password), full_name, role, badge, station, now),
            )

        case_id_to_rowid = {}
        for c in COMPLAINTS:
            analysis = {
                "engine": "Offline Forensic Engine (Demo Mode)",
                "category": c["category"],
                "risk_score": c["risk_score"],
                "risk_level": c["risk_level"],
                "summary": c["ai_summary"],
                "modus_operandi": "Coordinated digital fraud using reusable mule identifiers and social engineering.",
                "indicators": [
                    f"{key.replace('_', ' ').title()}: {', '.join(str(v) for v in vals[:3])}"
                    for key, vals in c["entities"].items() if vals
                ],
                "recommended_actions": [
                    "Freeze beneficiary account and preserve UPI receipts.",
                    "Correlate shared digital identifiers across linked complaints.",
                    "Escalate to district cyber cell for FIR under IT Act 66C/66D.",
                ],
                "entities": c["entities"],
                "language_detected": c["language"],
                "confidence": 0.9,
            }
            trace = [
                {"agent": "Intake Agent", "action": "Language & metadata normalisation", "result": f"Language: {c['language']}", "timestamp": "09:00:00 UTC"},
                {"agent": "Gemini Analysis Agent", "action": "Forensic NLP & entity extraction", "result": f"{c['category']} | Risk {c['risk_score']}/100", "timestamp": "09:00:02 UTC"},
                {"agent": "NetworkX Correlation Agent", "action": "Cross-case identifier matching", "result": "Shared mule indicators detected", "timestamp": "09:00:04 UTC"},
                {"agent": "Alerting Agent", "action": "Risk alert generation", "result": f"{c['risk_level']} priority alert raised", "timestamp": "09:00:05 UTC"},
                {"agent": "Review Orchestrator", "action": "Officer queue routing", "result": f"Status: {c['status']}", "timestamp": "09:00:06 UTC"},
            ]
            cur = conn.execute(
                """INSERT INTO complaints (
                    case_id, title, description, language, complainant_name, complainant_phone, complainant_email,
                    district, category, amount_loss, entities_json, evidence_json, status, risk_level, risk_score,
                    ai_summary, ai_analysis_json, agent_trace_json, linked_cases_json, cluster_id,
                    assigned_officer, review_notes, reviewed_by, reviewed_at, created_at, updated_at
                   ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, ?, ?, ?, '[]', '', ?, ?, ?, ?, ?, ?)""",
                (
                    c["case_id"], c["title"], c["description"], c["language"], c["complainant_name"],
                    c["complainant_phone"], c["complainant_email"], c["district"], c["category"],
                    c["amount_loss"], dumps(c["entities"]), c["status"], c["risk_level"], c["risk_score"],
                    c["ai_summary"], dumps(analysis), dumps(trace),
                    "Inspector K. Arun Kumar", c.get("review_notes", ""), c.get("reviewed_by", ""),
                    c.get("reviewed_at", ""), now, now,
                ),
            )
            case_id_to_rowid[c["case_id"]] = cur.lastrowid

        for ref, src, dst, amount, channel, ts, flagged, reason in TRANSACTIONS:
            conn.execute(
                """INSERT INTO transactions (txn_ref, from_account, to_account, amount, channel, timestamp, complaint_id, flagged, flag_reason, risk_level)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (ref, src, dst, amount, channel, ts, None, flagged, reason, "High" if amount >= 25000 else "Medium"),
            )

        # Link first transaction of each case to that case
        for c in COMPLAINTS:
            refs = c["entities"].get("txn_refs", [])
            if refs:
                conn.execute(
                    "UPDATE transactions SET complaint_id = ? WHERE txn_ref = ?",
                    (case_id_to_rowid[c["case_id"]], refs[0]),
                )

        annotate_clusters(conn)

        alerts = [
            ("TN-CYB-2026-0003", "High", "High-value investment scam cluster", "INR 1,85,000 diverted to mule account 60110098765432 across 4 linked cases.", "Financial Alert", "Open"),
            ("TN-CYB-2026-0001", "High", "Mule UPI ravi.mule99@okaxis active", "Same UPI handle appears in 3 complaints across Chennai, Madurai and Trichy.", "Connection Alert", "Open"),
            ("TN-CYB-2026-0006", "High", "Phishing domain secure-kyc-verify.tk", "Credential-harvesting URL and IP 103.21.44.88 linked to Tamil and Hindi complaints.", "Connection Alert", "Open"),
            ("TN-CYB-2026-0004", "High", "Serial task-scam phone 9123456780", "Repeat offender number reported in 4 separate complaints.", "Connection Alert", "Open"),
            ("TN-CYB-2026-0002", "Medium", "Pending officer review", "Tamil QR fraud case awaiting supervisor approval for bank freeze.", "Review Alert", "Open"),
            ("TN-CYB-2026-0009", "Medium", "Repeat refund scam pattern", "Same mule UPI used in fake e-commerce refund scam.", "Connection Alert", "Acknowledged"),
            ("TN-CYB-2026-0005", "Medium", "Utility impersonation SMS", "Urgency-based electricity disconnection threat detected.", "Risk Score", "Open"),
            ("TN-CYB-2026-0010", "Low", "Preventive advisory queued", "Attempted social engineering with zero financial loss.", "Review Alert", "Resolved"),
        ]
        for cid, severity, title, desc, category, status in alerts:
            conn.execute(
                """INSERT INTO alerts (complaint_id, case_id, severity, title, description, category, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (case_id_to_rowid.get(cid), cid, severity, title, desc, category, status, now),
            )
