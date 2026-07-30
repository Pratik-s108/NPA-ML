# Part 2: FastAPI Backend Plan

## Overview
This document outlines the plan for building the FastAPI backend for the NPA (Non-Performing Assets) prediction application. The backend will serve the trained machine learning model, handle user authentication, and provide API endpoints for predictions, model metrics, and feature importance.

## Project Structure
```
backend/
├── main.py                 # FastAPI application entry point
├── models/                 # Pydantic schemas and SQLAlchemy models
│   ├── __init__.py
│   ├── schemas.py          # Pydantic models for request/response validation
│   └── database.py         # SQLAlchemy models and database setup
├── routes/                 # API route handlers
│   ├── __init__.py
│   ├── predict.py          # Prediction endpoint
│   └── auth.py             # Authentication endpoints
├── ml/                     # Existing ML artifacts (model.pkl, metrics.json, etc.)
├── requirements.txt        # Python dependencies
└── .env.example            # Environment variables template
```

## Endpoints to Implement

### 1. Health Check
- **GET /api/health**
  - Returns: `{"status": "ok"}`

### 2. Model Metrics
- **GET /api/model-metrics**
  - Reads and returns `ml/metrics.json`
  - Returns JSON with: accuracy, precision, recall, f1, roc_auc, model_name, confusion_matrix

### 3. Feature Importance
- **GET /api/feature-importance**
  - Reads and returns `ml/top_features.json`
  - Returns sorted list of `{feature: string, importance: float}`

### 4. Prediction
- **POST /api/predict**
  - Accepts JSON with 10 raw user-facing fields:
    - age: int (18-100)
    - RevolvingUtilizationOfUnsecuredLines: float (0-1)
    - DebtRatio: float (>=0)
    - MonthlyIncome: float (>=0, nullable)
    - NumberOfTime30-59DaysPastDueNotWorse: int (>=0)
    - NumberOfTime60-89DaysPastDueNotWorse: int (>=0)
    - NumberOfTimes90DaysLate: int (>=0)
    - NumberOfDependents: int (>=0)
    - NumberOfOpenCreditLinesAndLoans: int (>=0)
    - NumberRealEstateLoansOrLines: int (>=0)
  - Server-side calculations:
    - total_past_due_count = sum of the three past due fields
    - income_to_debt_ratio = MonthlyIncome / (DebtRatio * 100 + 0.001) [handle division by zero]
  - Constructs 12-feature vector in exact order matching model training
  - Returns:
    ```json
    {
      "prediction": 0 or 1,
      "probability": float (probability of class 1),
      "risk_level": "Low" | "Medium" | "High"
    }
    ```
  - Risk levels: probability < 0.3 = Low, 0.3-0.7 = Medium, > 0.7 = High

### 5. Authentication
- **POST /api/auth/signup**
  - Fields: email (str), password (str), name (str)
  - Hashes password with bcrypt, stores user in SQLite
  - Returns user info (without password)

- **POST /api/auth/login**
  - Fields: email (str), password (str)
  - Verifies credentials, returns JWT token (expiry 24h)
  - Token secret from environment variable

- **POST /api/auth/forgot-password**
  - Field: email (str)
  - Generates reset token, stores with expiry (1h)
  - Sends reset link via email (Gmail SMTP)
  - Always returns success message (does not reveal if email exists)

- **POST /api/auth/reset-password**
  - Fields: token (str), new_password (str)
  - Validates token (not expired), updates password hash
  - Returns success message

## Technical Details

### Dependencies
- fastapi
- uvicorn[standard]
- python-jose[cryptography]
- passlib[bcrypt]
- python-multipart
- pydantic
- sqlalchemy
- alembic
- python-dotenv
- smtplib (standard library)
- email (standard library)

### Environment Variables (.env)
- JWT_SECRET: Secret key for signing JWT tokens
- GMAIL_ADDRESS: Gmail address for sending emails
- GMAIL_APP_PASSWORD: App-specific password for Gmail (not regular password)
- DATABASE_URL: SQLite database URL (default: sqlite:///./npa.db)

### CORS
- Allow origins: ["http://localhost:5173"] (React dev server)
- Allow methods: ["*"]
- Allow headers: ["*"]

### Database
- SQLite for simplicity (can be upgraded to PostgreSQL later)
- User table: id, email, name, hashed_password, is_active, created_at

### Security
- Passwords hashed with bcrypt via passlib
- JWT tokens for authentication
- Reset tokens expire after 1 hour
- Input validation via Pydantic
- No sensitive data leakage in error messages

## Implementation Order
1. Set up project structure and dependencies
2. Create database models and connection
3. Implement authentication routes (signup, login, forgot-password, reset-password)
4. Implement prediction endpoint with feature engineering
5. Implement model metrics and feature importance endpoints
6. Add health check and CORS middleware
7. Write requirements.txt and .env.example
8. Test all endpoints

## Testing Plan
- Start server with `uvicorn main:app --reload`
- Test /api/health
- Test /api/model-metrics and /api/feature-importance
- Test /api/predict with sample data
- Test auth endpoints (signup, login, forgot-password, reset-password)
- Verify CORS works with React frontend (later)