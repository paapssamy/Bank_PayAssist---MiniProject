"""
🏦 Global Bank PayAssist - Python Flask Backend
AI Chatbot for Banking Payment Assistance with Behavioral Payment Shield (BPS)

Technology Stack:
    - Python 3.10+, Flask 3.0
    - JWT Authentication (PyJWT)
    - Custom NLP Engine (Intent Classification + Entity Extraction)
    - Custom BPS Engine (4-factor Behavioral Fraud Detection)
    - MongoDB (optional) / In-Memory Demo Store

Author : Santhosh S
Guide  : Dr. G. Babu
"""

import os
import time
import bcrypt
import jwt
import random
from functools import wraps
from datetime import datetime, timedelta

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Import custom services
from services.demo_store import (
    users, accounts, transactions, behavioral_profiles,
    beneficiaries, alerts, conversations, sessions,
)
from services.nlp_engine import nlp_engine
from services.bps_engine import bps_engine

# ===================== FLASK APP =====================
app = Flask(__name__)
CORS(app)

JWT_SECRET = os.getenv("JWT_SECRET", "GlobalBankPayAssist_SecretKey_2025")
JWT_EXPIRE_DAYS = int(os.getenv("JWT_EXPIRE_DAYS", 7))


# ===================== JWT AUTH DECORATOR =====================
def token_required(f):
    """JWT Authentication decorator."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            return jsonify({"success": False, "message": "No token provided"}), 401
        token = auth_header.replace("Bearer ", "")
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            request.user = payload
        except jwt.ExpiredSignatureError:
            return jsonify({"success": False, "message": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"success": False, "message": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Admin-only decorator (use after @token_required)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not request.user.get("isAdmin"):
            return jsonify({"success": False, "message": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated


# ===================== ROOT & HEALTH CHECK =====================
@app.route("/", methods=["GET"])
def root():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "OK", "server": "GlobalBank PayAssist (Python/Flask)", "bps": "active"})


# ============================================================
#                     USER ROUTES
# ============================================================

@app.route("/api/users/register", methods=["POST"])
def register():
    """Register a new customer."""
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")

    if not all([name, email, password, phone]):
        return jsonify({"success": False, "message": "All fields are required"}), 400

    if any(u["email"] == email for u in users):
        return jsonify({"success": False, "message": "User already exists"}), 400

    user_id = f"user_{int(time.time() * 1000)}"
    acc_id = f"acc_{int(time.time() * 1000)}"
    acc_no = "GB" + str(random.randint(1000000000, 9999999999))

    users.append({
        "_id": user_id, "name": name, "email": email,
        "passwordHash": bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode(),
        "phone": phone, "isAdmin": False, "accountId": acc_id,
        "createdAt": datetime.utcnow().isoformat(),
    })
    accounts.append({
        "_id": acc_id, "accountNumber": acc_no, "userId": user_id,
        "balance": 50000.0, "type": "savings", "currency": "INR",
    })
    behavioral_profiles.append({
        "_id": f"bp_{int(time.time()*1000)}", "userId": user_id,
        "avgTypingSpeed": 50, "avgCorrections": 2,
        "commonAmounts": [500, 1000, 2000],
        "frequentBeneficiaries": [],
        "typicalTransactionTimes": [9, 10, 11, 14, 15, 16, 17],
        "avgTransactionAmount": 2000, "maxTransactionAmount": 10000,
        "totalTransactions": 0,
    })

    return jsonify({
        "success": True, "message": "Registration successful!",
        "user": {"name": name, "email": email, "phone": phone, "accountNumber": acc_no},
    }), 201


@app.route("/api/users/login", methods=["POST"])
def login():
    """Login with email + password, returns JWT token."""
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password required"}), 400

    user = next((u for u in users if u["email"] == email), None)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 400

    if not bcrypt.checkpw(password.encode(), user["passwordHash"].encode()):
        return jsonify({"success": False, "message": "Incorrect email or password"}), 400

    token = jwt.encode(
        {"userId": user["_id"], "isAdmin": user["isAdmin"],
         "exp": datetime.utcnow() + timedelta(days=JWT_EXPIRE_DAYS)},
        JWT_SECRET, algorithm="HS256",
    )

    return jsonify({
        "success": True, "user": user["email"], "name": user["name"],
        "token": token, "isAdmin": user["isAdmin"],
    })


# ============================================================
#                    ACCOUNT ROUTES
# ============================================================

@app.route("/api/accounts/balance", methods=["GET"])
@token_required
def get_balance():
    """Get user's account balance."""
    account = next((a for a in accounts if a["userId"] == request.user["userId"]), None)
    if not account:
        return jsonify({"success": False, "message": "Account not found"}), 404
    return jsonify({
        "success": True, "accountNumber": account["accountNumber"],
        "balance": account["balance"], "type": account["type"], "currency": account["currency"],
    })


@app.route("/api/accounts/history", methods=["GET"])
@token_required
def get_transaction_history():
    """Get user's transaction history."""
    limit = request.args.get("limit", 20, type=int)
    uid = request.user["userId"]
    txns = sorted(
        [t for t in transactions if t["userId"] == uid],
        key=lambda t: t["timestamp"], reverse=True,
    )[:limit]
    return jsonify({"success": True, "count": len(txns), "transactions": txns})


# ============================================================
#               CHAT ROUTE (NLP + BPS)
# ============================================================

@app.route("/api/chat/message", methods=["POST"])
@token_required
def chat_message():
    """Process a chat message through NLP engine and BPS."""
    data = request.get_json()
    message = data.get("message", "").strip()
    session_id = data.get("sessionId", f"session_{int(time.time())}")
    metadata = data.get("metadata", {})

    if not message:
        return jsonify({"success": False, "message": "Message is required"}), 400

    uid = request.user["userId"]

    # Track session for BPS
    if uid not in sessions:
        sessions[uid] = {
            "checkedBalance": False, "messageCount": 0,
            "sessionStartTime": time.time(), "sessionDurationSeconds": 0,
        }
    session = sessions[uid]
    session["messageCount"] += 1
    session["sessionDurationSeconds"] = round(time.time() - session["sessionStartTime"])

    # NLP Processing
    nlp_result = nlp_engine.process_message(message)
    intent = nlp_result["intent"]
    bot_response = ""
    response_data = None
    bps_alert = False

    # ---- Intent Handling ----
    if intent == "check_balance":
        account = next((a for a in accounts if a["userId"] == uid), None)
        session["checkedBalance"] = True
        if account:
            bal = f"{account['balance']:,.2f}"
            bot_response = (f"Your {account['type']} account ({account['accountNumber']}) "
                            f"balance is ₹{bal}. Is there anything else I can help with?")
            response_data = {"balance": account["balance"], "accountNumber": account["accountNumber"]}
        else:
            bot_response = "I couldn't find your account. Please contact support."

    elif intent == "transfer_funds":
        amount = nlp_result["entities"].get("amount")
        beneficiary = (nlp_result["entities"].get("beneficiaryName")
                       or nlp_result["entities"].get("upiId") or "")

        if not amount:
            bot_response = ("I'd like to help you transfer money. How much would you like to send, "
                            "and to whom?\n\nExample: \"Transfer ₹5000 to Priya\"")
        else:
            # BPS Evaluation
            profile = next((p for p in behavioral_profiles if p["userId"] == uid), {})
            user_bens = [b for b in beneficiaries if b["userId"] == uid]

            bps_result = bps_engine.evaluate(
                user_profile=profile,
                transaction={"amount": amount, "toAccount": beneficiary, "toBeneficiaryName": beneficiary},
                message_metadata=metadata,
                urgency_data=nlp_result["urgency"],
                session_data=session,
                beneficiaries=user_bens,
            )

            response_data = {"bpsResult": bps_result, "amount": amount, "beneficiary": beneficiary}

            if bps_result["blocked"]:
                bot_response = bps_result["message"]
                bps_alert = True
                alerts.append({
                    "_id": f"alt_{int(time.time()*1000)}", "userId": uid,
                    "type": "bps_security", "title": "BPS: Transaction Blocked",
                    "message": f"Transfer of ₹{amount} blocked. Score: {bps_result['compositeScore']}",
                    "amount": amount, "priority": "high", "isRead": False,
                    "createdAt": datetime.utcnow().isoformat(),
                })
            elif bps_result["requiresCoolingPeriod"]:
                bot_response = bps_result["message"]
                bps_alert = True
            elif bps_result["riskLevel"] == "medium":
                vq = bps_result.get("verificationQuestion", {})
                bot_response = bps_result["message"] + "\n\n" + vq.get("question", "Please verify your identity.")
                bps_alert = True
            else:
                # Low risk — process transfer
                account = next((a for a in accounts if a["userId"] == uid), None)
                if account and account["balance"] >= amount:
                    account["balance"] -= amount
                    txn_id = f"txn_{int(time.time()*1000)}"
                    transactions.append({
                        "_id": txn_id, "userId": uid,
                        "fromAccount": account["accountNumber"],
                        "toAccount": beneficiary, "toBeneficiaryName": beneficiary,
                        "amount": amount, "type": "transfer", "mode": "IMPS",
                        "status": "completed",
                        "description": f"Transfer to {beneficiary}",
                        "bpsRiskScore": bps_result["compositeScore"],
                        "timestamp": datetime.utcnow().isoformat(),
                    })
                    bal = f"{account['balance']:,.2f}"
                    bot_response = (f"{bps_result['message']}\n\n"
                                    f"₹{amount:,.2f} has been transferred to {beneficiary}.\n"
                                    f"New balance: ₹{bal}\nTransaction ID: {txn_id}")
                elif account:
                    bot_response = f"Insufficient balance. Your current balance is ₹{account['balance']:,.2f}"
                else:
                    bot_response = "Account not found. Please contact support."

    elif intent == "pay_bill":
        bill_type = nlp_result["entities"].get("billType", "utility")
        amount = nlp_result["entities"].get("amount")
        if not amount:
            bot_response = f"How much is your {bill_type} bill? Example: \"Pay ₹1500 electricity bill\""
        else:
            account = next((a for a in accounts if a["userId"] == uid), None)
            if account and account["balance"] >= amount:
                account["balance"] -= amount
                transactions.append({
                    "_id": f"txn_{int(time.time()*1000)}", "userId": uid,
                    "fromAccount": account["accountNumber"], "toAccount": "",
                    "toBeneficiaryName": bill_type.upper(), "amount": amount,
                    "type": "bill_payment", "mode": "internal", "status": "completed",
                    "description": f"{bill_type.capitalize()} bill payment",
                    "bpsRiskScore": 5, "timestamp": datetime.utcnow().isoformat(),
                })
                bot_response = (f"✅ Your {bill_type} bill of ₹{amount:,.2f} has been paid successfully!\n"
                                f"New balance: ₹{account['balance']:,.2f}")
            else:
                bot_response = "Insufficient balance for this bill payment."

    elif intent == "transaction_history":
        user_txns = sorted(
            [t for t in transactions if t["userId"] == uid],
            key=lambda t: t["timestamp"], reverse=True,
        )[:5]
        if user_txns:
            lines = ["Here are your recent transactions:\n"]
            for t in user_txns:
                icon = "⬇️" if t["type"] == "credit" else "⬆️"
                lines.append(f"{icon} {t['description']} — ₹{t['amount']:,.2f} ({t['status']})")
            bot_response = "\n".join(lines)
            response_data = {"transactions": user_txns}
        else:
            bot_response = "No transactions found."

    elif intent == "schedule_payment":
        amount = nlp_result["entities"].get("amount")
        beneficiary = nlp_result["entities"].get("beneficiaryName", "")
        if not amount:
            bot_response = "I'll help set up a scheduled payment. How much, and to whom?"
        else:
            alerts.append({
                "_id": f"alt_{int(time.time()*1000)}", "userId": uid,
                "type": "payment_reminder",
                "title": f"Scheduled: Payment to {beneficiary}",
                "message": f"Monthly payment of ₹{amount:,.2f} to {beneficiary}.",
                "amount": amount, "dueDate": (datetime.utcnow() + timedelta(days=30)).isoformat(),
                "isRead": False, "priority": "medium",
                "createdAt": datetime.utcnow().isoformat(),
            })
            bot_response = f"✅ Scheduled monthly payment of ₹{amount:,.2f} to {beneficiary}."

    elif intent in ("greeting", "help", "thank_you", "goodbye"):
        bot_response = nlp_engine.get_response(intent)

    else:
        bot_response = nlp_engine.get_response("unknown")

    # Save conversation
    convo = next((c for c in conversations if c["sessionId"] == session_id and c["userId"] == uid), None)
    if not convo:
        convo = {"_id": f"conv_{int(time.time()*1000)}", "userId": uid,
                 "sessionId": session_id, "messages": [], "isActive": True}
        conversations.append(convo)
    convo["messages"].append({"sender": "user", "text": message, "intent": intent, "timestamp": datetime.utcnow().isoformat()})
    convo["messages"].append({"sender": "bot", "text": bot_response, "bpsAlert": bps_alert, "timestamp": datetime.utcnow().isoformat()})

    return jsonify({
        "success": True,
        "response": bot_response,
        "nlp": {
            "intent": intent,
            "confidence": nlp_result["confidence"],
            "entities": nlp_result["entities"],
            "urgency": nlp_result["urgency"],
        },
        "data": response_data,
        "bpsAlert": bps_alert,
        "sessionId": session_id,
    })


# ============================================================
#                    TRANSFER ROUTE
# ============================================================

@app.route("/api/transfers/initiate", methods=["POST"])
@token_required
def initiate_transfer():
    """Direct fund transfer (non-chat)."""
    data = request.get_json()
    to_account = data.get("toAccount", "")
    amount = data.get("amount", 0)
    mode = data.get("mode", "IMPS")
    description = data.get("description", "Fund Transfer")
    uid = request.user["userId"]

    if not to_account or amount <= 0:
        return jsonify({"success": False, "message": "Valid account and amount required"}), 400

    # BPS check
    profile = next((p for p in behavioral_profiles if p["userId"] == uid), {})
    user_bens = [b for b in beneficiaries if b["userId"] == uid]
    session = sessions.get(uid, {"checkedBalance": False, "messageCount": 1, "sessionDurationSeconds": 120})

    bps_result = bps_engine.evaluate(
        user_profile=profile,
        transaction={"amount": amount, "toAccount": to_account},
        message_metadata={}, urgency_data={"score": 0, "matchedWords": []},
        session_data=session, beneficiaries=user_bens,
    )

    if bps_result["blocked"]:
        return jsonify({"success": False, "message": bps_result["message"], "bpsResult": bps_result})

    account = next((a for a in accounts if a["userId"] == uid), None)
    if not account:
        return jsonify({"success": False, "message": "Account not found"}), 404
    if account["balance"] < amount:
        return jsonify({"success": False, "message": "Insufficient balance"}), 400

    account["balance"] -= amount
    txn_id = f"txn_{int(time.time()*1000)}"
    transactions.append({
        "_id": txn_id, "userId": uid, "fromAccount": account["accountNumber"],
        "toAccount": to_account, "toBeneficiaryName": to_account,
        "amount": amount, "type": "transfer", "mode": mode, "status": "completed",
        "description": description, "bpsRiskScore": bps_result["compositeScore"],
        "timestamp": datetime.utcnow().isoformat(),
    })

    return jsonify({
        "success": True,
        "message": f"{bps_result['message']}\n\n₹{amount:,.2f} transferred to {to_account} via {mode}.",
        "transaction": {"_id": txn_id, "amount": amount, "newBalance": account["balance"]},
        "bpsResult": bps_result,
    })


# ============================================================
#                    BILL PAYMENT ROUTE
# ============================================================

@app.route("/api/bills/pay", methods=["POST"])
@token_required
def pay_bill():
    """Pay a utility bill."""
    data = request.get_json()
    bill_type = data.get("billType", "utility")
    amount = data.get("amount", 0)
    biller_id = data.get("billerId", "")
    uid = request.user["userId"]

    if amount <= 0:
        return jsonify({"success": False, "message": "Valid amount required"}), 400

    account = next((a for a in accounts if a["userId"] == uid), None)
    if not account:
        return jsonify({"success": False, "message": "Account not found"}), 404
    if account["balance"] < amount:
        return jsonify({"success": False, "message": "Insufficient balance"}), 400

    account["balance"] -= amount
    transactions.append({
        "_id": f"txn_{int(time.time()*1000)}", "userId": uid,
        "fromAccount": account["accountNumber"], "toAccount": biller_id,
        "toBeneficiaryName": bill_type.upper(), "amount": amount,
        "type": "bill_payment", "mode": "internal", "status": "completed",
        "description": f"{bill_type.capitalize()} bill payment",
        "bpsRiskScore": 3, "timestamp": datetime.utcnow().isoformat(),
    })

    return jsonify({
        "success": True,
        "message": f"{bill_type} bill of ₹{amount} paid successfully!",
        "newBalance": account["balance"],
    })


# ============================================================
#                    BPS ROUTES
# ============================================================

@app.route("/api/bps/evaluate", methods=["POST"])
@token_required
def bps_evaluate():
    """Standalone BPS risk evaluation."""
    data = request.get_json()
    uid = request.user["userId"]

    profile = next((p for p in behavioral_profiles if p["userId"] == uid), {})
    user_bens = [b for b in beneficiaries if b["userId"] == uid]
    session = sessions.get(uid, {"checkedBalance": False, "messageCount": 1, "sessionDurationSeconds": 120})

    urgency_data = (nlp_engine.calculate_urgency_score(data.get("originalMessage", ""))
                    if data.get("originalMessage") else {"score": 0, "matchedWords": []})

    result = bps_engine.evaluate(
        user_profile=profile,
        transaction={"amount": data.get("amount", 0), "toAccount": data.get("toAccount", ""),
                      "toBeneficiaryName": data.get("toBeneficiaryName", "")},
        message_metadata=data.get("messageMetadata", {}),
        urgency_data=urgency_data,
        session_data=session, beneficiaries=user_bens,
    )

    return jsonify({"success": True, "bpsResult": result})


@app.route("/api/bps/verify", methods=["POST"])
@token_required
def bps_verify():
    """Verify user identity for medium-risk transactions."""
    data = request.get_json()
    answer = data.get("answer", "")
    q_type = data.get("questionType", "")
    uid = request.user["userId"]
    user = next((u for u in users if u["_id"] == uid), None)

    verified = False
    if q_type == "phone_verify" and user:
        verified = answer == user["phone"][-4:]
    elif q_type == "account_type":
        acc = next((a for a in accounts if a["userId"] == uid), None)
        verified = answer.lower() == (acc or {}).get("type", "").lower()
    else:
        verified = bool(answer)

    return jsonify({
        "success": True, "verified": verified,
        "message": "✅ Identity verified! You may proceed." if verified
                   else "❌ Verification failed. Please try again or contact support.",
    })


# ============================================================
#                    ALERT ROUTES
# ============================================================

@app.route("/api/alerts/upcoming", methods=["GET"])
@token_required
def get_alerts():
    """Get user alerts and reminders."""
    uid = request.user["userId"]
    user_alerts = sorted(
        [a for a in alerts if a["userId"] == uid],
        key=lambda a: a.get("createdAt", ""), reverse=True,
    )
    return jsonify({"success": True, "count": len(user_alerts), "alerts": user_alerts})


@app.route("/api/alerts/<alert_id>/read", methods=["PUT"])
@token_required
def mark_alert_read(alert_id):
    """Mark an alert as read."""
    alert = next((a for a in alerts if a["_id"] == alert_id and a["userId"] == request.user["userId"]), None)
    if not alert:
        return jsonify({"success": False, "message": "Alert not found"}), 404
    alert["isRead"] = True
    return jsonify({"success": True, "message": "Alert marked as read"})


@app.route("/api/alerts/create", methods=["POST"])
@token_required
def create_scheduled_payment():
    """Create a scheduled payment reminder."""
    data = request.get_json()
    amount = data.get("amount", 0)
    beneficiary = data.get("toBeneficiaryName", "")
    if not amount or not beneficiary:
        return jsonify({"success": False, "message": "Amount and beneficiary required"}), 400

    alert = {
        "_id": f"alt_{int(time.time()*1000)}", "userId": request.user["userId"],
        "type": "payment_reminder",
        "title": f"Scheduled: {data.get('description', beneficiary)}",
        "message": f"Recurring {data.get('frequency', 'monthly')} payment of ₹{amount} to {beneficiary}.",
        "amount": amount,
        "dueDate": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "isRead": False, "priority": "medium",
        "createdAt": datetime.utcnow().isoformat(),
    }
    alerts.append(alert)
    return jsonify({"success": True, "message": f"Scheduled payment of ₹{amount} to {beneficiary} created.", "schedule": alert})


# ============================================================
#                    ADMIN ROUTES
# ============================================================

@app.route("/api/admin/dashboard", methods=["GET"])
@token_required
@admin_required
def admin_dashboard():
    """Admin analytics dashboard."""
    total_users = sum(1 for u in users if not u["isAdmin"])
    total_txns = len(transactions)
    total_volume = sum(t["amount"] for t in transactions)
    bps_flagged = sum(1 for t in transactions if t.get("bpsRiskScore", 0) > 25)
    avg_risk = (round(sum(t.get("bpsRiskScore", 0) for t in transactions) / total_txns)
                if total_txns > 0 else 0)

    recent = sorted(transactions, key=lambda t: t["timestamp"], reverse=True)[:10]
    bps_alerts_list = [a for a in alerts if a["type"] == "bps_security"]

    return jsonify({
        "success": True,
        "dashboard": {
            "totalUsers": total_users,
            "totalTransactions": total_txns,
            "totalVolume": total_volume,
            "bpsFlagged": bps_flagged,
            "avgRiskScore": avg_risk,
            "recentTransactions": recent,
            "bpsSecurityAlerts": bps_alerts_list,
            "activeConversations": sum(1 for c in conversations if c.get("isActive")),
        },
    })


@app.route("/api/admin/bps-config", methods=["GET"])
@token_required
@admin_required
def bps_config():
    """View BPS configuration."""
    return jsonify({
        "success": True,
        "config": {
            "lowThreshold": int(os.getenv("BPS_LOW_THRESHOLD", 25)),
            "mediumThreshold": int(os.getenv("BPS_MEDIUM_THRESHOLD", 50)),
            "highThreshold": int(os.getenv("BPS_HIGH_THRESHOLD", 75)),
            "coolingPeriodMinutes": int(os.getenv("BPS_COOLING_PERIOD_MINUTES", 10)),
            "weights": bps_engine.weights,
        },
    })


@app.route("/api/admin/flagged-transactions", methods=["GET"])
@token_required
@admin_required
def flagged_transactions():
    """Get BPS-flagged transactions."""
    flagged = sorted(
        [t for t in transactions if t.get("bpsRiskScore", 0) > 25],
        key=lambda t: t.get("bpsRiskScore", 0), reverse=True,
    )
    return jsonify({"success": True, "count": len(flagged), "transactions": flagged})


# ===================== MAIN =====================
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"""
=======================================================
  🏦 Global Bank PayAssist Server (Python/Flask)
  AI Chatbot with Behavioral Payment Shield (BPS)
  Running on: http://localhost:{port}
  Health:     http://localhost:{port}/api/health
  Mode:       Demo (in-memory data store)
=======================================================

  Demo Accounts:
  Customer: papaiyasamy@globalbank.com / Pass@123
  Admin:    admin@globalbank.com / Admin@123
""")
    app.run(host="0.0.0.0", port=port, debug=False)
