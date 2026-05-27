"""
Global Bank PayAssist - Behavioral Payment Shield (BPS) Engine
Novel conversational-level fraud prevention system.
Analyzes 4 behavioral dimensions BEFORE transactions reach the server.
"""
import os
import random
from datetime import datetime


class BPSEngine:
    """Behavioral Payment Shield - 4-factor fraud detection."""

    def __init__(self):
        self.thresholds = {
            "low": int(os.getenv("BPS_LOW_THRESHOLD", 25)),
            "medium": int(os.getenv("BPS_MEDIUM_THRESHOLD", 50)),
            "high": int(os.getenv("BPS_HIGH_THRESHOLD", 75)),
        }
        self.weights = {
            "typingPattern": 0.20,
            "languageUrgency": 0.25,
            "transactionAnomaly": 0.35,
            "sessionBehavior": 0.20,
        }

    def evaluate(self, user_profile: dict, transaction: dict,
                 message_metadata: dict, urgency_data: dict,
                 session_data: dict, beneficiaries: list) -> dict:
        """
        Main BPS evaluation.
        Returns composite risk score (0-100), risk level, and recommended action.
        """
        # 1. Typing Pattern Score
        typing_score = self._analyze_typing_pattern(user_profile, message_metadata)

        # 2. Language Urgency Score
        urgency_score = self._analyze_language_urgency(urgency_data)

        # 3. Transaction Anomaly Score
        anomaly_score = self._analyze_transaction_anomaly(user_profile, transaction, beneficiaries)

        # 4. Session Behavior Score
        session_score = self._analyze_session_behavior(session_data)

        # Weighted composite score
        composite = round(
            typing_score * self.weights["typingPattern"]
            + urgency_score * self.weights["languageUrgency"]
            + anomaly_score * self.weights["transactionAnomaly"]
            + session_score * self.weights["sessionBehavior"]
        )

        risk = self._determine_risk_level(composite)
        verification_question = None
        if risk["level"] == "medium":
            verification_question = self._generate_verification_question()

        return {
            "compositeScore": composite,
            "riskLevel": risk["level"],
            "action": risk["action"],
            "details": {
                "typingPatternScore": round(typing_score),
                "languageUrgencyScore": round(urgency_score),
                "transactionAnomalyScore": round(anomaly_score),
                "sessionBehaviorScore": round(session_score),
            },
            "verificationQuestion": verification_question,
            "message": risk["message"],
            "requiresCoolingPeriod": risk["level"] == "high",
            "coolingPeriodMinutes": int(os.getenv("BPS_COOLING_PERIOD_MINUTES", 10)) if risk["level"] == "high" else 0,
            "blocked": risk["level"] == "critical",
            "timestamp": datetime.utcnow().isoformat(),
        }

    # ---------- Factor 1: Typing Pattern ----------
    def _analyze_typing_pattern(self, profile: dict, metadata: dict) -> float:
        if not metadata or not metadata.get("typingSpeed"):
            return 10.0
        speed_dev = abs(metadata.get("typingSpeed", 50) - profile.get("avgTypingSpeed", 50))
        correction_dev = abs(metadata.get("corrections", 0) - profile.get("avgCorrections", 2))

        score = 0.0
        if speed_dev > 30:
            score += 40
        elif speed_dev > 20:
            score += 25
        elif speed_dev > 10:
            score += 10

        if correction_dev > 5:
            score += 30
        elif correction_dev > 3:
            score += 15

        return min(score, 100)

    # ---------- Factor 2: Language Urgency ----------
    def _analyze_language_urgency(self, urgency_data: dict) -> float:
        if not urgency_data:
            return 0.0
        return min(urgency_data.get("score", 0), 100)

    # ---------- Factor 3: Transaction Anomaly ----------
    def _analyze_transaction_anomaly(self, profile: dict, transaction: dict,
                                      beneficiaries: list) -> float:
        score = 0.0
        avg_amt = profile.get("avgTransactionAmount", 2000)
        max_amt = profile.get("maxTransactionAmount", 10000)
        txn_amt = transaction.get("amount", 0)

        # Amount anomaly
        if txn_amt > max_amt * 2:
            score += 35
        elif txn_amt > max_amt:
            score += 25
        elif txn_amt > avg_amt * 3:
            score += 20
        elif txn_amt > avg_amt * 2:
            score += 10

        # Beneficiary check
        to_acc = transaction.get("toAccount", "")
        to_name = (transaction.get("toBeneficiaryName") or "").lower()
        is_trusted = any(
            b.get("isTrusted") and (
                b.get("accountNo") == to_acc
                or b.get("upiId") == to_acc
                or (b.get("name") or "").lower() == to_name
            )
            for b in (beneficiaries or [])
        )
        if not is_trusted:
            score += 30

        # Time anomaly
        current_hour = datetime.now().hour
        typical = profile.get("typicalTransactionTimes", [9, 10, 11, 14, 15, 16])
        if not any(abs(t - current_hour) <= 2 for t in typical):
            score += 20

        return min(score, 100)

    # ---------- Factor 4: Session Behavior ----------
    def _analyze_session_behavior(self, session_data: dict) -> float:
        if not session_data:
            return 10.0
        score = 0.0

        if not session_data.get("checkedBalance"):
            score += 20

        msg_count = session_data.get("messageCount", 0)
        if msg_count < 2:
            score += 30
        elif msg_count < 4:
            score += 10

        duration = session_data.get("sessionDurationSeconds", 300)
        if duration < 30:
            score += 30
        elif duration < 60:
            score += 15

        return min(score, 100)

    # ---------- Risk Level ----------
    def _determine_risk_level(self, score: int) -> dict:
        cooling = os.getenv("BPS_COOLING_PERIOD_MINUTES", "10")
        if score >= self.thresholds["high"]:
            return {
                "level": "critical",
                "action": "block_and_alert",
                "message": "⚠️ SECURITY ALERT: This transaction has been flagged for review. "
                           "For your safety, please contact Global Bank customer care at "
                           "1800-XXX-XXXX to verify this transaction. Your funds are safe.",
            }
        if score >= self.thresholds["medium"]:
            return {
                "level": "high",
                "action": "cooling_period",
                "message": f"🔒 SECURITY NOTICE: For your protection, we've placed a {cooling}-minute "
                           "hold on this transaction. This is because we detected some unusual activity. "
                           "You'll be able to confirm after the cooling period.",
            }
        if score >= self.thresholds["low"]:
            return {
                "level": "medium",
                "action": "verify_identity",
                "message": "🔐 Quick security check: To protect your account, please answer a "
                           "verification question before we process this payment.",
            }
        return {
            "level": "low",
            "action": "proceed",
            "message": "✅ Transaction verified. Processing your payment...",
        }

    # ---------- Verification Question ----------
    def _generate_verification_question(self) -> dict:
        questions = [
            {"question": "What is the approximate amount of your last electricity bill payment?", "type": "amount_recall"},
            {"question": "Which person do you most frequently transfer money to?", "type": "beneficiary_recall"},
            {"question": "What type of account do you hold with Global Bank (savings/current)?", "type": "account_type"},
            {"question": "What is the last 4 digits of your registered mobile number?", "type": "phone_verify"},
        ]
        return random.choice(questions)


# Singleton instance
bps_engine = BPSEngine()
