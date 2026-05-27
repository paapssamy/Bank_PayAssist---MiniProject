"""
MongoDB Seed Script - Global Bank PayAssist (Python)
Run: python seed/seed_data.py
Populates MongoDB with demo data.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import bcrypt
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/globalbank-payassist")

def hash_pw(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

def seed():
    print("Connecting to MongoDB...")
    client = MongoClient(MONGO_URI)
    db = client["globalbank-payassist"]
    print("Connected!\n")

    # Clear
    for col in ["users", "accounts", "transactions", "conversations",
                "behavioral_profiles", "beneficiaries", "alerts"]:
        db[col].delete_many({})
    print("Cleared existing data.")

    # Users
    u1 = db.users.insert_one({"name": "Santhosh Kumar", "email": "santhosh@globalbank.com", "passwordHash": hash_pw("Pass@123"), "phone": "9876543210", "isAdmin": False}).inserted_id
    u2 = db.users.insert_one({"name": "Admin User", "email": "admin@globalbank.com", "passwordHash": hash_pw("Admin@123"), "phone": "9876500000", "isAdmin": True}).inserted_id
    u3 = db.users.insert_one({"name": "Priya Sharma", "email": "priya@globalbank.com", "passwordHash": hash_pw("Pass@123"), "phone": "9988776655", "isAdmin": False}).inserted_id
    print(f"Created 3 users")

    # Accounts
    a1 = db.accounts.insert_one({"accountNumber": "GB2024001001", "userId": str(u1), "balance": 85450.75, "type": "savings", "currency": "INR"}).inserted_id
    a2 = db.accounts.insert_one({"accountNumber": "GB2024001002", "userId": str(u2), "balance": 250000, "type": "current", "currency": "INR"}).inserted_id
    a3 = db.accounts.insert_one({"accountNumber": "GB2024001003", "userId": str(u3), "balance": 42300.50, "type": "savings", "currency": "INR"}).inserted_id
    db.users.update_one({"_id": u1}, {"$set": {"accountId": str(a1)}})
    db.users.update_one({"_id": u2}, {"$set": {"accountId": str(a2)}})
    db.users.update_one({"_id": u3}, {"$set": {"accountId": str(a3)}})
    print(f"Created 3 accounts")

    # Transactions
    db.transactions.insert_many([
        {"userId": str(u1), "fromAccount": "GB2024001001", "toAccount": "GB2024001003", "toBeneficiaryName": "Priya Sharma", "amount": 5000, "type": "transfer", "mode": "UPI", "status": "completed", "description": "Rent share", "bpsRiskScore": 8, "timestamp": "2025-05-20T10:30:00"},
        {"userId": str(u1), "fromAccount": "GB2024001001", "toAccount": "", "toBeneficiaryName": "TNEB", "amount": 1850, "type": "bill_payment", "mode": "internal", "status": "completed", "description": "Electricity bill May", "bpsRiskScore": 5, "timestamp": "2025-05-18T14:15:00"},
        {"userId": str(u1), "fromAccount": "GB2024001001", "toAccount": "GB2024001001", "toBeneficiaryName": "", "amount": 45000, "type": "credit", "mode": "NEFT", "status": "completed", "description": "Salary credit", "bpsRiskScore": 0, "timestamp": "2025-05-01T09:00:00"},
        {"userId": str(u1), "fromAccount": "GB2024001001", "toAccount": "9988776655@upi", "toBeneficiaryName": "Priya Sharma", "amount": 2500, "type": "transfer", "mode": "UPI", "status": "completed", "description": "Dinner split", "bpsRiskScore": 10, "timestamp": "2025-05-15T20:45:00"},
        {"userId": str(u1), "fromAccount": "GB2024001001", "toAccount": "", "toBeneficiaryName": "Airtel", "amount": 599, "type": "bill_payment", "mode": "internal", "status": "completed", "description": "Mobile recharge", "bpsRiskScore": 3, "timestamp": "2025-05-10T11:20:00"},
    ])
    print("Created 5 transactions")

    # Behavioral Profiles
    db.behavioral_profiles.insert_many([
        {"userId": str(u1), "avgTypingSpeed": 45, "avgCorrections": 2, "commonAmounts": [500, 1000, 2500, 5000], "frequentBeneficiaries": ["Priya Sharma", "TNEB", "Airtel"], "typicalTransactionTimes": [9, 10, 11, 14, 15, 16, 20], "avgTransactionAmount": 3000, "maxTransactionAmount": 10000, "totalTransactions": 25},
        {"userId": str(u2), "avgTypingSpeed": 55, "avgCorrections": 1, "commonAmounts": [10000, 25000, 50000], "frequentBeneficiaries": ["Vendor A", "Payroll"], "typicalTransactionTimes": [9, 10, 11, 12, 13, 14, 15, 16, 17], "avgTransactionAmount": 25000, "maxTransactionAmount": 100000, "totalTransactions": 150},
        {"userId": str(u3), "avgTypingSpeed": 40, "avgCorrections": 3, "commonAmounts": [500, 1500, 3000], "frequentBeneficiaries": ["Santhosh Kumar", "Flipkart"], "typicalTransactionTimes": [10, 11, 18, 19, 20], "avgTransactionAmount": 2000, "maxTransactionAmount": 8000, "totalTransactions": 18},
    ])
    print("Created 3 behavioral profiles")

    # Beneficiaries
    db.beneficiaries.insert_many([
        {"userId": str(u1), "name": "Priya Sharma", "accountNo": "GB2024001003", "ifsc": "GLBK0001234", "upiId": "priya@upi", "bank": "Global Bank", "isTrusted": True},
        {"userId": str(u1), "name": "Ravi Kumar", "accountNo": "SBI00998877", "ifsc": "SBIN0005432", "upiId": "ravi@sbi", "bank": "SBI", "isTrusted": True},
        {"userId": str(u1), "name": "TNEB", "accountNo": "TNEB_BILLS", "ifsc": "", "upiId": "", "bank": "Utility", "isTrusted": True},
        {"userId": str(u3), "name": "Santhosh Kumar", "accountNo": "GB2024001001", "ifsc": "GLBK0001234", "upiId": "santhosh@upi", "bank": "Global Bank", "isTrusted": True},
    ])
    print("Created 4 beneficiaries")

    # Alerts
    db.alerts.insert_many([
        {"userId": str(u1), "type": "payment_reminder", "title": "Electricity Bill Due", "message": "Your TNEB bill of approx Rs.1,900 is due on June 5th.", "amount": 1900, "dueDate": "2025-06-05", "isRead": False, "priority": "medium", "createdAt": "2025-05-25T08:00:00"},
        {"userId": str(u1), "type": "spending_alert", "title": "Monthly Spending Update", "message": "You've spent Rs.9,949 this month. That's 15% more than last month.", "amount": 9949, "isRead": False, "priority": "low", "createdAt": "2025-05-28T09:00:00"},
        {"userId": str(u1), "type": "payment_reminder", "title": "Mobile Recharge Due", "message": "Your Airtel plan expires in 3 days. Last recharge: Rs.599.", "amount": 599, "dueDate": "2025-06-10", "isRead": False, "priority": "low", "createdAt": "2025-05-27T10:00:00"},
    ])
    print("Created 3 alerts")

    print("\n✅ Database seeded successfully!")
    client.close()

if __name__ == "__main__":
    seed()
