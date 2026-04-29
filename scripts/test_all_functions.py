"""
Comprehensive test of ALL PhisherGuide functions and endpoints.
"""
import requests
import json
import sys

BASE = "http://localhost:8000"
PASS = 0
FAIL = 0

def test(name, func):
    global PASS, FAIL
    try:
        result = func()
        if result:
            print(f"  [PASS] {name}")
            PASS += 1
        else:
            print(f"  [FAIL] {name} - returned falsy")
            FAIL += 1
    except Exception as e:
        print(f"  [FAIL] {name} - {e}")
        FAIL += 1

print("=" * 70)
print("PhisherGuide - Full Function Test Suite")
print("=" * 70)

# --- API Endpoints ---
print("\n--- API Endpoints ---")

test("GET /health", lambda: requests.get(f"{BASE}/health").status_code == 200)
test("GET /api/alerts", lambda: requests.get(f"{BASE}/api/alerts").status_code == 200)
test("GET /api/config", lambda: requests.get(f"{BASE}/api/config").status_code == 200)
test("PATCH /api/config", lambda: requests.patch(f"{BASE}/api/config", json={"threshold_high": 0.85}).status_code == 200)
test("GET /api/search?q=paypal", lambda: requests.get(f"{BASE}/api/search?q=paypal").status_code == 200)
test("GET /dashboard (HTML)", lambda: requests.get(f"{BASE}/dashboard").status_code == 200)
test("GET /dashboard/styles.css", lambda: requests.get(f"{BASE}/dashboard/styles.css").status_code == 200)
test("GET /dashboard/app.js", lambda: requests.get(f"{BASE}/dashboard/app.js").status_code == 200)

# --- POST /analyze ---
print("\n--- Analysis Pipeline ---")

import time
payload = {
    "message_id": f"test-full-{int(time.time())}",
    "sender": "phish@evil-bank.com",
    "recipient": "victim@company.com",
    "subject": "Urgent: Verify your bank account",
    "body": "Click here to verify your account: http://evil-bank.com/login",
    "urls": ["http://evil-bank.com/login"]
}

def test_analyze():
    r = requests.post(f"{BASE}/analyze", json=payload)
    if r.status_code != 200:
        print(f"    Response: {r.status_code} {r.text[:200]}")
        return False
    data = r.json()
    # Check all required fields exist
    for field in ["message_id", "threat_score", "verdict", "action", "reason", "model_scores"]:
        if field not in data:
            print(f"    Missing field: {field}")
            return False
    print(f"    Score: {data['threat_score']:.1f} | Verdict: {data['verdict']} | Action: {data['action']}")
    return True

test("POST /analyze (full pipeline)", test_analyze)

# Test with no URLs
payload_no_urls = {
    "message_id": f"test-full-clean-{int(time.time())}",
    "sender": "friend@legit.com",
    "recipient": "user@company.com",
    "subject": "Lunch tomorrow?",
    "body": "Hey, want to grab lunch tomorrow?",
    "urls": []
}
test("POST /analyze (clean email)", lambda: requests.post(f"{BASE}/analyze", json=payload_no_urls).status_code == 200)

# --- Module Imports ---
print("\n--- Module Imports ---")

test("import src.api.schemas", lambda: __import__("src.api.schemas"))
test("import src.db.models", lambda: __import__("src.db.models"))
test("import src.db.session", lambda: __import__("src.db.session"))
test("import src.models.registry", lambda: __import__("src.models.registry"))
test("import src.models.ensemble", lambda: __import__("src.models.ensemble"))
test("import src.models.xgb_classifier", lambda: __import__("src.models.xgb_classifier"))
test("import src.scoring.engine", lambda: __import__("src.scoring.engine"))
test("import src.alert.quarantine", lambda: __import__("src.alert.quarantine"))
test("import src.recovery.incident_response", lambda: __import__("src.recovery.incident_response"))
test("import src.features.url_features", lambda: __import__("src.features.url_features"))
test("import src.features.feature_store", lambda: __import__("src.features.feature_store"))
test("import src.features.threat_intel", lambda: __import__("src.features.threat_intel"))
test("import src.ingestion.email_ingestor", lambda: __import__("src.ingestion.email_ingestor"))
test("import config.settings", lambda: __import__("config.settings"))

# --- Feature Extraction ---
print("\n--- Feature Extraction ---")

def test_url_features():
    from src.features.url_features import URLFeatureExtractor
    ext = URLFeatureExtractor()
    feats = ext.extract_features("http://evil-bank.com/login-verify")
    return feats and "entropy" in feats and "has_suspicious_keywords" in feats

test("URL Feature Extraction", test_url_features)

def test_email_ingestor():
    from src.ingestion.email_ingestor import EmailIngestor
    ing = EmailIngestor()
    raw = """From: test@example.com\r\nTo: user@company.com\r\nSubject: Test\r\nMessage-ID: <test123>\r\nContent-Type: text/plain\r\n\r\nHello world http://example.com"""
    result = ing.parse_mime(raw)
    return result.sender == "test@example.com" and len(result.urls) > 0

test("Email MIME Parsing", test_email_ingestor)

def test_quarantine():
    from src.alert.quarantine import QuarantineManager
    qm = QuarantineManager()
    v, a, r = qm.evaluate_action(90.0)
    return v.value == "phishing" and a.value == "quarantine"

test("Quarantine Manager (high threat)", test_quarantine)

def test_quarantine_low():
    from src.alert.quarantine import QuarantineManager
    qm = QuarantineManager()
    v, a, r = qm.evaluate_action(20.0)
    return v.value == "clean" and a.value == "allow"

test("Quarantine Manager (low threat)", test_quarantine_low)

def test_incident_response():
    from src.recovery.incident_response import IncidentResponder
    ir = IncidentResponder()
    ir.execute_recovery("test@company.com", 96.0)
    return True

test("Incident Response (critical)", test_incident_response)

# --- Summary ---
print("\n" + "=" * 70)
total = PASS + FAIL
print(f"Results: {PASS}/{total} passed, {FAIL}/{total} failed")
if FAIL > 0:
    print("STATUS: SOME FUNCTIONS ARE BROKEN")
    sys.exit(1)
else:
    print("STATUS: ALL FUNCTIONS WORKING")
    sys.exit(0)
