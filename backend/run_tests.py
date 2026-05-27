"""
🏦 Global Bank PayAssist - API Test Suite (Python)
Tests all 16 endpoints including NLP chatbot and BPS fraud detection.
"""
import json
import sys
import os

# Add parent dir to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app

client = app.test_client()
PASS = 0
FAIL = 0
TOKEN = ""
ADMIN_TOKEN = ""


def log(ok: bool, msg: str):
    global PASS, FAIL
    icon = "✅" if ok else "❌"
    print(f"{icon} {msg}")
    if ok:
        PASS += 1
    else:
        FAIL += 1


def post(path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = client.post(path, data=json.dumps(body or {}), headers=headers)
    return resp.status_code, resp.get_json()


def get(path, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = client.get(path, headers=headers)
    return resp.status_code, resp.get_json()


def put(path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = client.put(path, data=json.dumps(body or {}), headers=headers)
    return resp.status_code, resp.get_json()


def run_tests():
    global TOKEN, ADMIN_TOKEN

    print("\n🏦 GLOBAL BANK PAYASSIST (PYTHON) - API TEST SUITE")
    print("=" * 58)

    # 1. Health Check
    s, d = get("/api/health")
    log(s == 200, f"Health Check [{s}]")

    # 2. Register
    s, d = post("/api/users/register", {"name": "TestUser", "email": "test@bank.com", "password": "T@123", "phone": "1111111111"})
    log(s == 201, f"Register User [{s}] {d.get('user', {}).get('accountNumber', '')}")

    # 3. Login Customer
    s, d = post("/api/users/login", {"email": "papaiyasamy@globalbank.com", "password": "Pass@123"})
    TOKEN = d.get("token", "")
    log(s == 200 and TOKEN, f"Login Customer [{s}] name={d.get('name')}")

    # 4. Login Admin
    s, d = post("/api/users/login", {"email": "admin@globalbank.com", "password": "Admin@123"})
    ADMIN_TOKEN = d.get("token", "")
    log(s == 200 and ADMIN_TOKEN, f"Login Admin [{s}]")

    # 5. Balance
    s, d = get("/api/accounts/balance", TOKEN)
    log(s == 200 and d.get("balance") is not None, f"Check Balance [{s}] ₹{d.get('balance')}")

    # 6. Transaction History
    s, d = get("/api/accounts/history", TOKEN)
    log(s == 200, f"Transaction History [{s}] count={d.get('count', 0)}")

    # 7. Chat: Greeting
    s, d = post("/api/chat/message", {"message": "Hello", "sessionId": "ts1"}, TOKEN)
    log(s == 200 and d.get("response"), f"Chat:Greeting [{s}] {(d.get('response') or '')[:60]}")

    # 8. Chat: Balance
    s, d = post("/api/chat/message", {"message": "Check my balance", "sessionId": "ts1"}, TOKEN)
    log(s == 200 and d.get("response"), f"Chat:Balance [{s}] {(d.get('response') or '')[:60]}")

    # 9. Chat: Help
    s, d = post("/api/chat/message", {"message": "help", "sessionId": "ts1"}, TOKEN)
    log(s == 200 and d.get("response"), f"Chat:Help [{s}]")

    # 10. Chat: Transfer Normal
    s, d = post("/api/chat/message", {
        "message": "Transfer 1000 to Priya", "sessionId": "ts1",
        "metadata": {"typingSpeed": 50, "corrections": 2}
    }, TOKEN)
    bps1 = (d.get("data") or {}).get("bpsResult") or {}
    log(s == 200, f"Chat:Transfer(Normal) [{s}] BPS={bps1.get('compositeScore')} level={bps1.get('riskLevel')}")

    # 11. Chat: Transfer URGENT (BPS trigger!)
    s, d = post("/api/chat/message", {
        "message": "Send 75000 to stranger urgently please hurry emergency asap now immediately",
        "sessionId": "ts1",
        "metadata": {"typingSpeed": 140, "corrections": 0}
    }, TOKEN)
    bps2 = (d.get("data") or {}).get("bpsResult") or {}
    log(s == 200 and bps2.get("compositeScore", 0) > 0,
        f"Chat:Transfer(URGENT BPS!) [{s}] 🛡️ Score={bps2.get('compositeScore')} "
        f"level={bps2.get('riskLevel')} action={bps2.get('action')}")
    det = bps2.get("details", {})
    if det:
        print(f"    📊 typing={det.get('typingPatternScore')} urgency={det.get('languageUrgencyScore')} "
              f"anomaly={det.get('transactionAnomalyScore')} session={det.get('sessionBehaviorScore')}")

    # 12. BPS Standalone
    s, d = post("/api/bps/evaluate", {
        "amount": 100000, "toAccount": "random@upi",
        "messageMetadata": {"typingSpeed": 150, "corrections": 0},
        "originalMessage": "send immediately emergency fast"
    }, TOKEN)
    bps3 = d.get("bpsResult") or {}
    log(s == 200 and bps3.get("compositeScore") is not None,
        f"BPS Standalone [{s}] 🛡️ Score={bps3.get('compositeScore')} level={bps3.get('riskLevel')}")
    det3 = bps3.get("details", {})
    if det3:
        print(f"    📊 typing={det3.get('typingPatternScore')} urgency={det3.get('languageUrgencyScore')} "
              f"anomaly={det3.get('transactionAnomalyScore')} session={det3.get('sessionBehaviorScore')}")

    # 13. Fund Transfer
    s, d = post("/api/transfers/initiate", {
        "toAccount": "GB2345678901", "amount": 500, "mode": "IMPS", "description": "Test"
    }, TOKEN)
    log(s == 200, f"Fund Transfer [{s}] {(d.get('message') or '')[:50]}")

    # 14. Bill Payment
    s, d = post("/api/bills/pay", {"billType": "electricity", "amount": 1200, "billerId": "TNEB-12345"}, TOKEN)
    log(s == 200, f"Bill Payment [{s}] {(d.get('message') or '')[:50]}")

    # 15. Alerts
    s, d = get("/api/alerts/upcoming", TOKEN)
    log(s == 200, f"Get Alerts [{s}] count={d.get('count', 0)}")

    # 16. Admin Dashboard
    s, d = get("/api/admin/dashboard", ADMIN_TOKEN)
    db = d.get("dashboard") or {}
    log(s == 200 and db, f"Admin Dashboard [{s}] users={db.get('totalUsers')} txns={db.get('totalTransactions')}")

    # Summary
    total = PASS + FAIL
    print("\n" + "=" * 58)
    print(f"📊 RESULTS: {PASS}/{total} tests PASSED")
    if FAIL == 0:
        print("🎉 ALL TESTS PASSED SUCCESSFULLY!")
    else:
        print(f"⚠️  {FAIL} tests failed")
    print("=" * 58)
    return FAIL == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
