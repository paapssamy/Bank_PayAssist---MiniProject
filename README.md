# Global Bank PayAssist (Python Edition)

## AI Chatbot for Banking Payment Assistance with Behavioral Payment Shield

MCA Mini Project | SRM Institute | June 2025

### Tech Stack
- Backend: Python 3.10+, Flask 3.0, PyJWT, bcrypt
- Frontend: React Native 0.73, React Navigation
- Database: MongoDB (optional - has in-memory demo)
- AI/NLP: Custom Intent Classifier + Entity Extractor
- Security: Behavioral Payment Shield (4-factor fraud detection)

### Quick Start
```bash
cd backend
pip install -r requirements.txt
python app.py         # Start server on port 5000
python run_tests.py   # Run 16 API tests (all should pass)
```

### Demo Credentials
- Customer: papaiyasamy@globalbank.com / Pass@123
- Admin: admin@globalbank.com / Admin@123

### BPS Risk Score Formula
Score = (Typing x 20%) + (Urgency x 25%) + (Anomaly x 35%) + (Session x 20%)
- 0-25: Low (proceed) | 26-50: Medium (verify) | 51-75: High (cooling) | 76-100: Critical (block)

### Test Results: 16/16 PASSED
