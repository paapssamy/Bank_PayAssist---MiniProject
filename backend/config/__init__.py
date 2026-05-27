"""
Global Bank PayAssist - Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    PORT = int(os.getenv("PORT", 5000))
    JWT_SECRET = os.getenv("JWT_SECRET", "GlobalBankPayAssist_SecretKey_2025")
    JWT_EXPIRE_DAYS = int(os.getenv("JWT_EXPIRE_DAYS", 7))
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/globalbank-payassist")
    BPS_LOW_THRESHOLD = int(os.getenv("BPS_LOW_THRESHOLD", 25))
    BPS_MEDIUM_THRESHOLD = int(os.getenv("BPS_MEDIUM_THRESHOLD", 50))
    BPS_HIGH_THRESHOLD = int(os.getenv("BPS_HIGH_THRESHOLD", 75))
    BPS_COOLING_PERIOD_MINUTES = int(os.getenv("BPS_COOLING_PERIOD_MINUTES", 10))
