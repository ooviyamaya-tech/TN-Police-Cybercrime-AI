"""Gemini-powered complaint analysis with a deterministic offline fallback.

When GEMINI_API_KEY is configured, complaints are analysed by Google Gemini.
Otherwise the built-in multilingual forensic heuristics run so the entire
application works out of the box for hackathon demonstrations.
"""
import json
import re
from typing import Any

from ..config import GEMINI_API_KEY, GEMINI_MODEL

CATEGORIES = [
    "UPI / Payment Fraud",
    "Investment / Trading Scam",
    "Phishing / Fake KYC",
    "Job / Task Scam",
    "Impersonation / Social Engineering",
    "Cyberstalking / Harassment",
    "Fake E-Commerce / Delivery Fraud",
    "Ransomware / Malware",
    "Other Cybercrime",
]

# Multilingual signal terms (English, Tamil, Tanglish, Telugu, Hindi)
SIGNALS: dict[str, list[str]] = {
    "UPI / Payment Fraud": [
        "upi", "gpay", "google pay", "phonepe", "paytm", "qr", "qr code", "scan",
        "upi id", "paise", "paisa", "transfer", "refund", "advance", "paid",
        "பணம்", "யூபிஐ", "ஸ்கேன்", "கட்டணம்", "திருப்பிச் செலுத்து",
        "panam", "upi", "scan pann", "refund", "kattanam",
        "డబ్బు", "యూపీఐ", "చెల్లింపు", "రిఫండ్",
        "पैसे", "यूपीआई", "भुगतान", "रिफंड", "स्कैन",
    ],
    "Investment / Trading Scam": [
        "invest", "investment", "trading", "crypto", "bitcoin", "mutual fund",
        "stock", "profit", "double", "returns", "portfolio", "broker", "app",
        "முதலீடு", "லாபம்", "கிரிப்டோ", "வணிகம்",
        "invest", "profit", "double panam", "laabam",
        "పెట్టుబడి", "లాభం", "క్రిప్టో", "ట్రేడింగ్",
        "निवेश", "मुनाफा", "क्रिप्टो", "ट्रेडिंग", "दोगुना",
    ],
    "Phishing / Fake KYC": [
        "phishing", "otp", "kyc", "link", "sms", "fake website", "login",
        "bank account blocked", "suspended", "verify", "card", "cvv",
        "ஒடிபி", "கேவைசி", "இணைப்பு", "தடை", "வங்கி",
        "otp", "kyc", "link", "bank block", "verify pann",
        "ఓటీపీ", "కేవైసీ", "లింక్", "ఖాతా", "బ్లాక్",
        "ओटीपी", "केवाईसी", "लिंक", "खाता", "ब्लॉक", "सस्पेंड",
    ],
    "Job / Task Scam": [
        "job", "part time", "task", "salary", "subscription", "commission",
        "like", "review", "weekly", "offer letter", "recruiter", "work from home",
        "வேலை", "சம்பளம்", "பணி", "வீட்டில் இருந்து",
        "velai", "sambalam", "task", "part time",
        "ఉద్యోగం", "జీతం", "పని", "టాస్క్",
        "नौकरी", "वेतन", "काम", "टास्क", "घर से",
    ],
    "Impersonation / Social Engineering": [
        "impersonat", "pretended", "posing as", "police", "officer", "aadhaar",
        "govt", "government", "electricity", "customs", "courier", "friend",
        "whatsapp", "telegram", "social media", "facebook", "instagram", "profile",
        "அடையாளம்", "காவலர்", "அரசு", "நண்பர்", "ஃபேஸ்புக்", "வாட்ஸ்அப்",
        "police", "aadhaar", "whatsapp", "friend", "pose",
        "పోలీసు", "ప్రభుత్వం", "స్నేహితుడు", "వాట్సాప్",
        "पुलिस", "सरकार", "आधार", "दोस्त", "व्हाट्सएप", "平行于",
    ],
    "Cyberstalking / Harassment": [
        "harass", "threat", "blackmail", "sextort", "stalk", "obscene",
        "morning", "defam", "fake account", "leak", "video", "photo",
        "துன்புறுத்தல்", "மிரட்டல்", "போலி கணக்கு", "படம்",
        "threat", "blackmail", "fake account", "photo",
        "బెదిరింపు", "వేధింపు", "నకిలీ ఖాతా", "ఫోటో",
        "धमकी", "ब्लैकमेल", "फर्जी खाता", "तस्वीर", "परेशान",
    ],
    "Fake E-Commerce / Delivery Fraud": [
        "order", "delivery", "parcel", "courier", "product", "seller", "refund",
        "coupon", "website", "online shop", "amazon", "flipkart", "package",
        "ஆர்டர்", "டெலிவரி", "பார்சல்", "விற்பனையாளர்",
        "order", "delivery", "parcel", "seller",
        "ఆర్డర్", "డెలివరీ", "పార్సిల్", "రిఫండ్",
        "ऑर्डर", "डिलीवरी", "पार्सल", "विक्रेता", "रिफंड",
    ],
    "Ransomware / Malware": [
        "ransom", "encrypt", "virus", "malware", "trojan", "hacked", "apk",
        "remote access", "screen share", "anydesk", "teamviewer", "spyware",
        "வைரஸ்", "ஹேக்", "இயந்திரம்", "பூட்டு",
        "virus", "hack", "apk", "screen share",
        "వైరస్", "హ్యాక్", "లాక్", "ఎన్‌క్రిప్ట్",
        "वायरस", "हैक", "लॉक", "स्क्रीन शेयर", "एन्क्रिप्ट",
    ],
}

HIGH_RISK_TERMS = [
    "otp", "ransom", "blackmail", "sextort", "threat", "crypto", "bitcoin",
    "double", "guaranteed", "urgent", "immediately", "lottery", "aadhaar",
    "cvv", "screen share", "anydesk", "teamviewer", "mule", "laundering",
    "அவசரம்", "உடனே", "இரட்டை", "மிரட்டல்", "ஒடிபி",
    "urgent", "immediately", "double", "threat", "otp",
    "అత్యవసరం", "వెంటనే", "రెట్టింపు", "బెదిరింపు",
    "तुरंत", "अवसर", "दोगुना", "धमकी", "ओटीपी",
]

RE_PATTERNS = {
    "phones": re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"),
    "upi_ids": re.compile(r"\b[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,}\b"),
    "accounts": re.compile(r"\b(?:\d{9,18}|[A-Z]{2}\d{2}[A-Z0-9]{11,30})\b"),
    "urls": re.compile(r"(?:https?://|www\.)[^\s,;'\")]+", re.I),
    "txn_refs": re.compile(r"\b(?:TXN|UTR|REF|UPI|NEFT|IMPS)[-/]?[A-Z0-9]{6,20}\b", re.I),
    "ip_addresses": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    "ifsc": re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"),
}


def extract_entities(text: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for key, pattern in RE_PATTERNS.items():
        matches = [m.group(0).strip() for m in pattern.finditer(text)]
        # Normalize phone numbers to 10 digits
        if key == "phones":
            matches = [re.sub(r"\D", "", m)[-10:] for m in matches]
        if key == "upi_ids":
            matches = [m.lower() for m in matches]
        if key == "txn_refs":
            matches = [m.upper() for m in matches]
        found[key] = sorted(set(matches))
    amounts = [float(a.replace(",", "")) for a in re.findall(r"(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d{1,2})?)", text, re.I)]
    found["amounts"] = sorted(set(amounts), reverse=True)
    return found


def detect_language(text: str) -> str:
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "Tamil"
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "Telugu"
    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"
    return "Tanglish" if any(w in text.lower() for w in ["pann", "panam", "velai", "iruku", "enna", "kuduth", "soll", "oru"]) else "English"


def heuristic_analysis(payload: dict[str, Any]) -> dict[str, Any]:
    text = f"{payload.get('title', '')} {payload.get('description', '')}"
    lower = text.lower()
    entities = extract_entities(text)
    category = payload.get("category", "Auto-Detect")
    scores = {}
    if not category or category == "Auto-Detect":
        for cat, terms in SIGNALS.items():
            scores[cat] = sum(1 for term in terms if term in lower)
        if entities["upi_ids"] and scores.get("Investment / Trading Scam", 0) < 2 and scores.get("Job / Task Scam", 0) < 2:
            scores["UPI / Payment Fraud"] += 5
        category = max(scores, key=scores.get) if max(scores.values(), default=0) > 0 else "Other Cybercrime"

    amount = float(payload.get("amount_loss") or 0)
    if amount <= 0 and entities["amounts"]:
        amount = entities["amounts"][0]

    score = 28
    if amount >= 100000:
        score += 30
    elif amount >= 25000:
        score += 22
    elif amount >= 10000:
        score += 16
    elif amount >= 5000:
        score += 10
    score += min(12, 4 * len(entities["upi_ids"]) + 3 * len(entities["accounts"]) + 3 * len(entities["phones"]))
    score += min(10, 3 * sum(1 for t in HIGH_RISK_TERMS if t in lower))
    if any(scores.get(c, 0) >= 2 for c in ["Investment / Trading Scam", "Ransomware / Malware", "Phishing / Fake KYC"]):
        score += 10
    score = max(15, min(98, score))
    risk_level = "High" if score >= 70 else ("Medium" if score >= 45 else "Low")

    lang = payload.get("language") or detect_language(text)
    summary = (
        f"Complaint registered in {lang} and classified as {category}. "
        f"Reported loss: INR {amount:,.2f}. "
        f"Extracted {sum(len(v) for v in entities.values())} forensic indicators "
        f"({len(entities['phones'])} phone numbers, {len(entities['upi_ids'])} UPI IDs, "
        f"{len(entities['accounts'])} account/reference numbers, {len(entities['urls'])} URLs). "
        f"Assigned preliminary risk: {risk_level} ({score}/100)."
    )
    indicators = [
        f"{key.replace('_', ' ').title()}: {', '.join(str(v) for v in vals[:4])}"
        for key, vals in entities.items()
        if vals
    ]
    if not indicators:
        indicators = ["No explicit digital identifiers found; narrative pattern analysis applied."]

    return {
        "engine": "Offline Forensic Engine (Demo Mode)",
        "category": category,
        "risk_score": score,
        "risk_level": risk_level,
        "summary": summary,
        "modus_operandi": (
            f"Pattern consistent with {category.lower()}: suspect(s) contacted the complainant, "
            "established trust or urgency, and induced a transfer or credential disclosure. "
            "Extracted identifiers should be cross-matched against existing cases for mule-network detection."
        ),
        "indicators": indicators[:8],
        "recommended_actions": [
            "Freeze / alert the beneficiary account through the bank's fraud desk under IT Act 66C/66D.",
            "Preserve device logs, SMS, UPI receipts and call detail records as digital evidence.",
            "Correlate extracted phone numbers, UPI IDs and accounts with the statewide complaint graph.",
            "Issue a risk alert to the district cyber cell and escalate to officer review." if risk_level == "High"
            else "Monitor linked identifiers and route for officer verification.",
        ],
        "entities": entities,
        "language_detected": lang,
        "confidence": 0.82,
    }


GEMINI_PROMPT = """You are a senior Tamil Nadu Police cybercrime forensic AI analyst.
Analyze the following cybercrime complaint and return ONLY a valid JSON object (no markdown fences).
The complaint may be in Tamil, English, Tanglish, Telugu or Hindi. Understand all of them.

Return this exact schema:
{
  "category": "one of: UPI / Payment Fraud, Investment / Trading Scam, Phishing / Fake KYC, Job / Task Scam, Impersonation / Social Engineering, Cyberstalking / Harassment, Fake E-Commerce / Delivery Fraud, Ransomware / Malware, Other Cybercrime",
  "risk_score": integer 0-100,
  "risk_level": "High" if >=70, "Medium" if >=45, else "Low",
  "summary": "2-3 sentence professional case summary in English",
  "modus_operandi": "2 sentence description of the suspected method",
  "indicators": ["short forensic indicator strings"],
  "recommended_actions": ["actionable investigation steps for TN Police"],
  "entities": {
    "phones": ["10 digit Indian mobile numbers"],
    "upi_ids": ["UPI handles"],
    "accounts": ["bank account numbers, transaction references, UTR/REF IDs"],
    "urls": ["suspicious links"],
    "txn_refs": ["transaction reference codes"],
    "ip_addresses": ["IP addresses"],
    "amounts": [numbers]
  },
  "language_detected": "Tamil | English | Tanglish | Telugu | Hindi",
  "confidence": float 0-1
}

COMPLAINT:
Title: {title}
Language tag: {language}
District: {district}
Reported loss (INR): {amount}
Complainant: {complainant}
Description:
{description}
"""


def _call_gemini(payload: dict[str, Any]) -> dict[str, Any] | None:
    if not GEMINI_API_KEY:
        return None
    prompt = GEMINI_PROMPT.format(
        title=payload.get("title", ""),
        language=payload.get("language", "English"),
        district=payload.get("district", "Chennai"),
        amount=payload.get("amount_loss", 0),
        complainant=payload.get("complainant_name", ""),
        description=payload.get("description", ""),
    )
    try:
        raw_text = ""
        # New google-genai SDK
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=GEMINI_API_KEY)
            response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            raw_text = response.text or ""
        except ImportError:
            import google.generativeai as genai  # type: ignore

            genai.configure(api_key=GEMINI_API_KEY)
            response = genai.GenerativeModel(GEMINI_MODEL).generate_content(prompt)
            raw_text = response.text or ""

        raw_text = raw_text.strip()
        if raw_text.startswith("```"):
            raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.S)
        data = json.loads(raw_text)
        if not isinstance(data, dict):
            return None

        heuristic = heuristic_analysis(payload)
        merged_entities = heuristic["entities"]
        gemini_entities = data.get("entities") or {}
        for key, vals in gemini_entities.items():
            if isinstance(vals, list):
                merged_entities.setdefault(key, [])
                merged_entities[key] = sorted(set(str(v) for v in vals + merged_entities[key]))

        score = int(data.get("risk_score", heuristic["risk_score"]))
        score = max(0, min(100, score))
        level = "High" if score >= 70 else ("Medium" if score >= 45 else "Low")
        return {
            "engine": f"Google Gemini AI ({GEMINI_MODEL})",
            "category": data.get("category") or heuristic["category"],
            "risk_score": score,
            "risk_level": level,
            "summary": data.get("summary") or heuristic["summary"],
            "modus_operandi": data.get("modus_operandi") or heuristic["modus_operandi"],
            "indicators": data.get("indicators") or heuristic["indicators"],
            "recommended_actions": data.get("recommended_actions") or heuristic["recommended_actions"],
            "entities": merged_entities,
            "language_detected": data.get("language_detected") or detect_language(payload.get("description", "")),
            "confidence": float(data.get("confidence", 0.9)),
        }
    except Exception as exc:  # noqa: BLE001 - never break complaint registration on AI failure
        print(f"[Gemini] falling back to offline engine: {exc}")
        return None


def analyze_complaint(payload: dict[str, Any]) -> dict[str, Any]:
    result = _call_gemini(payload)
    if result:
        return result
    return heuristic_analysis(payload)
