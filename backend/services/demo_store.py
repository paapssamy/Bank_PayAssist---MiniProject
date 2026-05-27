"""
Global Bank PayAssist - In-Memory Demo Store
Works without MongoDB for development / demonstration
"""
import bcrypt
from datetime import datetime, timedelta


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


# ========== USERS ==========
users = [
    {
        "_id": "user_001",
        "name": "Papaiya Samy",
        "email": "papaiyasamy@globalbank.com",
        "passwordHash": _hash("Pass@123"),
        "phone": "9876543210",
        "isAdmin": False,
        "accountId": "acc_001",
        "createdAt": "2024-06-01T00:00:00",
    },
    {
        "_id": "user_002",
        "name": "Admin User",
        "email": "admin@globalbank.com",
        "passwordHash": _hash("Admin@123"),
        "phone": "9876500000",
        "isAdmin": True,
        "accountId": "acc_002",
        "createdAt": "2024-01-01T00:00:00",
    },
    {
        "_id": "user_003",
        "name": "Priya Sharma",
        "email": "priya@globalbank.com",
        "passwordHash": _hash("Pass@123"),
        "phone": "9988776655",
        "isAdmin": False,
        "accountId": "acc_003",
        "createdAt": "2024-08-15T00:00:00",
    },
]

# ========== ACCOUNTS ==========
accounts = [
    {"_id": "acc_001", "accountNumber": "GB2024001001", "userId": "user_001", "balance": 85450.75, "type": "savings", "currency": "INR"},
    {"_id": "acc_002", "accountNumber": "GB2024001002", "userId": "user_002", "balance": 250000.00, "type": "current", "currency": "INR"},
    {"_id": "acc_003", "accountNumber": "GB2024001003", "userId": "user_003", "balance": 42300.50, "type": "savings", "currency": "INR"},
]

# ========== TRANSACTIONS ==========
transactions = [
    {"_id": "txn_001", "userId": "user_001", "fromAccount": "GB2024001001", "toAccount": "GB2024001003", "toBeneficiaryName": "Priya Sharma", "amount": 5000, "type": "transfer", "mode": "UPI", "status": "completed", "description": "Rent share", "bpsRiskScore": 8, "timestamp": "2025-05-20T10:30:00"},
    {"_id": "txn_002", "userId": "user_001", "fromAccount": "GB2024001001", "toAccount": "", "toBeneficiaryName": "TNEB", "amount": 1850, "type": "bill_payment", "mode": "internal", "status": "completed", "description": "Electricity bill May", "bpsRiskScore": 5, "timestamp": "2025-05-18T14:15:00"},
    {"_id": "txn_003", "userId": "user_001", "fromAccount": "GB2024001001", "toAccount": "GB2024001001", "toBeneficiaryName": "", "amount": 45000, "type": "credit", "mode": "NEFT", "status": "completed", "description": "Salary credit", "bpsRiskScore": 0, "timestamp": "2025-05-01T09:00:00"},
    {"_id": "txn_004", "userId": "user_001", "fromAccount": "GB2024001001", "toAccount": "9988776655@upi", "toBeneficiaryName": "Priya Sharma", "amount": 2500, "type": "transfer", "mode": "UPI", "status": "completed", "description": "Dinner split", "bpsRiskScore": 10, "timestamp": "2025-05-15T20:45:00"},
    {"_id": "txn_005", "userId": "user_001", "fromAccount": "GB2024001001", "toAccount": "", "toBeneficiaryName": "Airtel", "amount": 599, "type": "bill_payment", "mode": "internal", "status": "completed", "description": "Mobile recharge", "bpsRiskScore": 3, "timestamp": "2025-05-10T11:20:00"},
]

# ========== BEHAVIORAL PROFILES ==========
behavioral_profiles = [
    {"_id": "bp_001", "userId": "user_001", "avgTypingSpeed": 45, "avgCorrections": 2, "commonAmounts": [500, 1000, 2500, 5000], "frequentBeneficiaries": ["Priya Sharma", "TNEB", "Airtel"], "typicalTransactionTimes": [9, 10, 11, 14, 15, 16, 20], "avgTransactionAmount": 3000, "maxTransactionAmount": 10000, "totalTransactions": 25},
    {"_id": "bp_002", "userId": "user_002", "avgTypingSpeed": 55, "avgCorrections": 1, "commonAmounts": [10000, 25000, 50000], "frequentBeneficiaries": ["Vendor A", "Payroll"], "typicalTransactionTimes": [9, 10, 11, 12, 13, 14, 15, 16, 17], "avgTransactionAmount": 25000, "maxTransactionAmount": 100000, "totalTransactions": 150},
    {"_id": "bp_003", "userId": "user_003", "avgTypingSpeed": 40, "avgCorrections": 3, "commonAmounts": [500, 1500, 3000], "frequentBeneficiaries": ["Santhosh Kumar", "Flipkart"], "typicalTransactionTimes": [10, 11, 18, 19, 20], "avgTransactionAmount": 2000, "maxTransactionAmount": 8000, "totalTransactions": 18},
]

# ========== BENEFICIARIES ==========
beneficiaries = [
    {"_id": "ben_001", "userId": "user_001", "name": "Priya Sharma", "accountNo": "GB2024001003", "ifsc": "GLBK0001234", "upiId": "priya@upi", "bank": "Global Bank", "isTrusted": True},
    {"_id": "ben_002", "userId": "user_001", "name": "Ravi Kumar", "accountNo": "SBI00998877", "ifsc": "SBIN0005432", "upiId": "ravi@sbi", "bank": "SBI", "isTrusted": True},
    {"_id": "ben_003", "userId": "user_001", "name": "TNEB", "accountNo": "TNEB_BILLS", "ifsc": "", "upiId": "", "bank": "Utility", "isTrusted": True},
    {"_id": "ben_004", "userId": "user_003", "name": "Santhosh Kumar", "accountNo": "GB2024001001", "ifsc": "GLBK0001234", "upiId": "santhosh@upi", "bank": "Global Bank", "isTrusted": True},
]

# ========== ALERTS ==========
alerts = [
    {"_id": "alt_001", "userId": "user_001", "type": "payment_reminder", "title": "Electricity Bill Due", "message": "Your TNEB bill of approx ₹1,900 is due on June 5th.", "amount": 1900, "dueDate": "2025-06-05", "isRead": False, "priority": "medium", "createdAt": "2025-05-25T08:00:00"},
    {"_id": "alt_002", "userId": "user_001", "type": "spending_alert", "title": "Monthly Spending Update", "message": "You've spent ₹9,949 this month. That's 15% more than last month.", "amount": 9949, "dueDate": None, "isRead": False, "priority": "low", "createdAt": "2025-05-28T09:00:00"},
    {"_id": "alt_003", "userId": "user_001", "type": "payment_reminder", "title": "Mobile Recharge Due", "message": "Your Airtel plan expires in 3 days. Last recharge: ₹599.", "amount": 599, "dueDate": "2025-06-10", "isRead": False, "priority": "low", "createdAt": "2025-05-27T10:00:00"},
]

# ========== CONVERSATIONS ==========
conversations = []

# ========== SESSION TRACKER (for BPS) ==========
sessions = {}
