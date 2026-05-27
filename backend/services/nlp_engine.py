"""
Global Bank PayAssist - NLP Engine (Python)
TF-IDF style keyword scoring for Intent Classification
Regular Expression based Entity Extraction
Urgency Score Analysis for BPS
"""
import re
import random

# ===================== INTENT PATTERNS =====================
INTENT_PATTERNS = {
    "check_balance": {
        "keywords": ["balance", "how much", "money", "available", "account balance",
                     "check balance", "show balance", "my balance", "remaining", "funds"],
        "weight": 1.0,
        "responses": [
            "Your current account balance is ₹{balance}. Is there anything else you'd like to do?",
            "Here's your balance: ₹{balance} in your {accountType} account. Need anything else?",
        ],
    },
    "transfer_funds": {
        "keywords": ["transfer", "send", "pay", "send money", "transfer money",
                     "send to", "pay to", "give", "remit", "wire"],
        "weight": 1.0,
        "responses": [
            "I'll help you transfer ₹{amount} to {beneficiary}. Let me verify this for your security.",
            "Processing transfer of ₹{amount} to {beneficiary} via {mode}.",
        ],
    },
    "pay_bill": {
        "keywords": ["bill", "electricity", "water", "gas", "phone bill", "recharge",
                     "broadband", "wifi", "internet", "pay bill", "utility", "mobile recharge", "dth"],
        "weight": 1.0,
        "responses": [
            "I'll process your {billType} bill payment of ₹{amount}.",
            "Your {billType} bill of ₹{amount} is ready to be paid. Shall I proceed?",
        ],
    },
    "transaction_history": {
        "keywords": ["history", "transactions", "recent", "last transactions", "statement",
                     "past payments", "show transactions", "recent activity", "mini statement"],
        "weight": 1.0,
        "responses": [
            "Here are your recent transactions:",
            "Your last {count} transactions are listed below:",
        ],
    },
    "schedule_payment": {
        "keywords": ["schedule", "recurring", "auto pay", "autopay", "every month",
                     "monthly", "remind", "reminder", "set up", "regular payment", "standing instruction"],
        "weight": 1.0,
        "responses": [
            "I'll set up a scheduled payment of ₹{amount} for {description}.",
            "Recurring payment of ₹{amount} scheduled successfully.",
        ],
    },
    "greeting": {
        "keywords": ["hello", "hi", "hey", "good morning", "good afternoon",
                     "good evening", "howdy", "namaste", "hola"],
        "weight": 0.8,
        "responses": [
            "Hello! Welcome to Global Bank PayAssist. How can I help you today?",
            "Hi there! I'm your Global Bank assistant. You can ask me to check your balance, transfer money, pay bills, or view transactions.",
            "Welcome back! What would you like to do today?",
        ],
    },
    "help": {
        "keywords": ["help", "what can you do", "options", "features", "menu", "commands", "guide", "assist"],
        "weight": 0.8,
        "responses": [
            "I can help you with:\n• Check account balance\n• Transfer money (NEFT/IMPS/UPI)\n• Pay bills (electricity, phone, broadband)\n• View transaction history\n• Schedule recurring payments\n\nJust type what you need!",
        ],
    },
    "thank_you": {
        "keywords": ["thank", "thanks", "thank you", "thx", "appreciated", "great"],
        "weight": 0.6,
        "responses": [
            "You're welcome! Is there anything else I can help you with?",
            "Happy to help! Let me know if you need anything else.",
        ],
    },
    "goodbye": {
        "keywords": ["bye", "goodbye", "see you", "exit", "quit", "close", "end"],
        "weight": 0.6,
        "responses": [
            "Goodbye! Thank you for banking with Global Bank. Have a great day!",
            "See you next time! Your Global Bank account is always secure.",
        ],
    },
}

# ===================== ENTITY PATTERNS =====================
ENTITY_PATTERNS = {
    "amount": [
        r'(?:rs\.?|₹|inr|rupees?)\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
        r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:rs\.?|₹|inr|rupees?)',
        r'(?:transfer|send|pay)\s+(\d+(?:,\d{3})*)',
        r'(\d{3,})',
    ],
    "upiId": [r'([a-zA-Z0-9._-]+@[a-zA-Z]+)'],
    "accountNumber": [
        r'(?:account|a/c|ac)\s*(?:no\.?|number|#)?\s*(\d{8,18})',
        r'\b(\d{10,18})\b',
    ],
    "beneficiaryName": [
        r'(?:to|for)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'(?:send|transfer|pay)\s+(?:rs\.?|₹|inr)?\s*\d+\s+(?:to|for)\s+(\w+)',
        r'(?:to|for)\s+(\w+)',
    ],
    "paymentMode": [r'\b(neft|imps|upi|rtgs)\b'],
    "billType": [r'\b(electricity|water|gas|phone|mobile|broadband|wifi|internet|dth|recharge)\b'],
}

# ===================== URGENCY KEYWORDS (for BPS) =====================
URGENCY_KEYWORDS = [
    ("urgent", 15), ("urgently", 15), ("immediately", 14), ("hurry", 13),
    ("fast", 10), ("quick", 10), ("quickly", 10), ("asap", 14),
    ("now", 8), ("right now", 12), ("emergency", 16),
    ("do it fast", 14), ("please hurry", 13), ("time sensitive", 12),
]


class NLPEngine:
    """NLP Engine for Intent Classification + Entity Extraction"""

    def classify_intent(self, message: str) -> dict:
        """Classify the intent of a user message using keyword scoring."""
        lower = message.lower().strip()
        best_intent = "unknown"
        best_score = 0.0
        matched_keywords = []

        for intent_name, data in INTENT_PATTERNS.items():
            score = 0.0
            matched = []
            for kw in data["keywords"]:
                if kw.lower() in lower:
                    score += len(kw.split()) * data["weight"]
                    matched.append(kw)
            if score > best_score:
                best_score = score
                best_intent = intent_name
                matched_keywords = matched

        confidence = min(best_score / 3.0, 1.0)
        return {
            "intent": best_intent if confidence > 0.2 else "unknown",
            "confidence": round(confidence, 2),
            "matchedKeywords": matched_keywords,
        }

    def extract_entities(self, message: str) -> dict:
        """Extract entities from user message using regex patterns."""
        extracted = {}
        for entity_name, patterns in ENTITY_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, message, re.IGNORECASE)
                if match and match.group(1):
                    val = match.group(1)
                    if entity_name == "amount":
                        val = float(val.replace(",", ""))
                    elif entity_name == "paymentMode":
                        val = val.upper()
                    elif entity_name == "billType":
                        val = val.lower()
                    elif entity_name == "beneficiaryName":
                        val = val.strip()
                    extracted[entity_name] = val
                    break
        return extracted

    def calculate_urgency_score(self, message: str) -> dict:
        """Calculate urgency score from message (used by BPS)."""
        lower = message.lower()
        total_score = 0
        matched_words = []
        for word, score in URGENCY_KEYWORDS:
            if word in lower:
                total_score += score
                matched_words.append(word)
        return {"score": min(total_score, 100), "matchedWords": matched_words}

    def get_response(self, intent: str) -> str:
        """Get a random response template for the given intent."""
        data = INTENT_PATTERNS.get(intent)
        if not data:
            return ("I'm not sure I understand. You can ask me to check balance, "
                    "transfer money, pay bills, or view transactions. Type 'help' for more options.")
        return random.choice(data["responses"])

    def process_message(self, message: str) -> dict:
        """Full NLP pipeline: classify intent + extract entities + urgency."""
        intent_result = self.classify_intent(message)
        entities = self.extract_entities(message)
        urgency = self.calculate_urgency_score(message)
        return {
            **intent_result,
            "entities": entities,
            "urgency": urgency,
            "originalMessage": message,
        }


# Singleton instance
nlp_engine = NLPEngine()
