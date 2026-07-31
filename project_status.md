# NPA Insight Project Status

## Current application state

| Area | Status | Notes |
|---|---|---|
| Frontend | Ready | React/Vite interface with landing, sign-up, sign-in, dashboard, About NPA page, shared header/footer, password visibility controls, and responsive styling. |
| Backend | Ready to run locally | FastAPI API serves authentication, predictions, metrics, and feature importance on port 8000. |
| Authentication | Implemented | Passwords use bcrypt hashing; successful sign-up/login returns a 24-hour JWT. |
| Database | Implemented | SQLite via SQLAlchemy stores local user accounts. |
| Model serving | Implemented | The saved Random Forest model serves predictions from ten borrower inputs plus two server-engineered features. |
| Documentation | Updated | README documents architecture, model rationale, setup, API routes, and retraining. |

## Current model

- **Model:** RandomForestClassifier
- **Selection method:** comparison of Logistic Regression, Random Forest, XGBoost, and LightGBM using stratified validation and ROC-AUC as the primary metric
- **Saved ROC-AUC:** 0.8684
- **Saved accuracy:** 0.8484
- **Interpretation:** feature importance is exposed through the API and displayed on the dashboard

## Local run checklist

1. Install the backend dependencies: `venv\Scripts\python.exe -m pip install -r backend\requirements.txt`.
2. Start FastAPI: `venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload`.
3. Start Vite: `npm --prefix frontend run dev`.
4. Use the Vite URL shown in the terminal (normally port 5173; port 5174 is also supported).
5. Confirm `http://localhost:8000/api/health` returns `status: ok` before testing authentication.

## Recent improvements

- Added a local CORS rule for Vite ports 5173–5179, including the active port 5174.
- Added a password show/hide control on sign-up and sign-in screens.
- Added protected dashboard header/footer and an About NPA page.
- Rebuilt README and project-status documentation around the active React/FastAPI/SQLite architecture.

## Remaining recommended work

- Add automated API and UI tests.
- Add a `.env.example` with `JWT_SECRET` and database settings.
- Add rate limiting and password-reset token invalidation before production deployment.
- Use a managed database and a non-default secret outside local development.
