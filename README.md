# NPA Insight: Loan Default Risk Assessment

NPA Insight is a full-stack educational application for estimating the risk that a loan applicant may default. It uses the **Give Me Some Credit** dataset and a trained machine-learning model to turn borrower information into a probability, prediction, and low/medium/high risk label.

> This project supports credit-risk learning and internal review. It must not be used as the sole basis for a lending decision.

## What is an NPA?

A **non-performing asset (NPA)** is a loan or credit facility that is no longer generating expected payments. In lending, repeated or long overdue payments are a major sign of default risk. Banks monitor NPAs because they can reduce income, require additional loss provisions, and affect available capital.

## Technology stack

| Layer | Technologies | Purpose |
|---|---|---|
| Frontend | JavaScript, React 19, React Router, Vite, Chart.js | Responsive user interface, sign-up/sign-in, dashboard, and feature chart |
| Backend | Python, FastAPI, Pydantic, Uvicorn | REST API, request validation, authentication, and model serving |
| Database | SQLite, SQLAlchemy | Local user account storage |
| Authentication | bcrypt via Passlib, JWT via python-jose | Password hashing and signed session tokens |
| Machine learning | pandas, NumPy, scikit-learn, joblib | Data preparation, training, evaluation, and model loading |

## Machine-learning model

The application serves a **RandomForestClassifier** stored in `backend/ml/model.pkl`.

### Why Random Forest?

Random Forest was selected because it achieved the best evaluation result in the saved training run, with **ROC-AUC 0.8684**. It is a strong fit for tabular credit data because it:

- learns non-linear relationships between debt, income, utilization, and payment history;
- reduces overfitting by combining many decision trees;
- handles feature interactions without manually defining every rule; and
- provides feature importance values for dashboard interpretation.

The training pipeline compares Logistic Regression, Random Forest, XGBoost, and LightGBM with stratified cross-validation. Random Forest is kept as the served model because its performance and built-in feature importance offer a practical balance of predictive power and explainability for this project.

### Training approach

1. Load the Give Me Some Credit training data.
2. Remove duplicates, cap implausible values, and impute missing income/dependents values.
3. Add `total_past_due_count` and `income_to_debt_ratio` features.
4. Use stratified splits and SMOTE to address the imbalanced default class.
5. Compare candidate models using ROC-AUC as the primary selection metric.
6. Train the selected model and save the model, metrics, and feature importances.

Current saved metrics:

| Metric | Value |
|---|---:|
| Accuracy | 0.8484 |
| Precision | 0.2620 |
| Recall | 0.6983 |
| F1 score | 0.3810 |
| ROC-AUC | 0.8684 |

## Project structure

```text
backend/
  main.py                 FastAPI entry point
  routes/                 Authentication and prediction routes
  models/                 Database and Pydantic models
  ml/                     Trained model, metrics, feature importances, training script
frontend/
  src/pages/              Landing, auth, dashboard, and About NPA pages
  src/components/         Shared header, footer, chart, and form components
data/                     Source credit-risk dataset
```

## Run locally

### Prerequisites

- Node.js 18 or later
- Python 3.11 or later

### 1. Install backend dependencies

From the project root in PowerShell:

```powershell
.\venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
```

If the virtual environment does not exist, create it first:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
```

### 2. Start the backend

Keep this command running in one terminal:

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

The API is available at [http://localhost:8000/api/docs](http://localhost:8000/api/docs). A successful health check is available at [http://localhost:8000/api/health](http://localhost:8000/api/health).

### 3. Install and start the frontend

Open a second terminal in the project root:

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

Open the Vite URL printed in the terminal—normally `http://localhost:5173`. If that port is occupied, Vite may use `5174`; the backend permits both local development ports.

### 4. Use the application

1. Create an account on **Sign up**. Passwords must contain at least eight characters, an uppercase letter, lowercase letter, number, and special character.
2. Sign in.
3. Enter the ten borrower fields in the dashboard.
4. Select **Assess risk** to receive the model probability and risk category.

## API overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Service health check |
| POST | `/api/auth/signup` | Create an account and return a JWT |
| POST | `/api/auth/login` | Sign in and return a JWT |
| GET | `/api/auth/me` | Return the signed-in user |
| POST | `/api/predict` | Get a default-risk prediction |
| GET | `/api/model-metrics` | Return saved evaluation metrics |
| GET | `/api/feature-importance` | Return model feature importances |

## Retraining the model

The application runs with the included trained model. Retraining requires the optional comparison-model packages:

```powershell
.\venv\Scripts\python.exe -m pip install pandas imbalanced-learn xgboost lightgbm
.\venv\Scripts\python.exe .\backend\ml\train_model.py
```

This overwrites the model artifacts in `backend/ml/`. Review the metrics before replacing a model used for demonstrations.
# ml-project
