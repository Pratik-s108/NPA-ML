"""
Prediction endpoint for NPA (loan default) model.
Reads 10 raw user-facing fields, computes 2 engineered features server-side,
constructs the 12-feature vector in exactly the order the model was trained on.
"""
import json
import os

import joblib
import numpy as np
from fastapi import APIRouter, HTTPException

from backend.models.schemas import PredictRequest, PredictResponse

router = APIRouter()

# Load model and feature importance at startup
_MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.pkl")
_TOP_FEATURES_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "top_features.json")
_METRICS_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "metrics.json")

model = joblib.load(_MODEL_PATH)
with open(_TOP_FEATURES_PATH) as f:
    top_features = json.load(f)


def _build_feature_vector(data: PredictRequest) -> np.ndarray:
    """
    Build the 12-feature vector in the exact order the model expects.
    The last 2 features are engineered server-side from the 10 raw inputs.

    Order:
      1  RevolvingUtilizationOfUnsecuredLines
      2  age
      3  NumberOfTime30-59DaysPastDueNotWorse
      4  DebtRatio
      5  MonthlyIncome
      6  NumberOfOpenCreditLinesAndLoans
      7  NumberOfTimes90DaysLate
      8  NumberRealEstateLoansOrLines
      9  NumberOfTime60-89DaysPastDueNotWorse
     10  NumberOfDependents
     11  total_past_due_count  (engineered)
     12  income_to_debt_ratio   (engineered)
    """
    # Raw features 1-10
    rev_util = data.RevolvingUtilizationOfUnsecuredLines
    age = data.age
    num_30_59 = data.NumberOfTime30_59DaysPastDueNotWorse
    debt_ratio = data.DebtRatio
    monthly_income = data.MonthlyIncome if data.MonthlyIncome is not None else 0.0
    num_open_credit = data.NumberOfOpenCreditLinesAndLoans
    num_90_late = data.NumberOfTimes90DaysLate
    num_real_estate = data.NumberRealEstateLoansOrLines
    num_60_89 = data.NumberOfTime60_89DaysPastDueNotWorse
    num_dependents = data.NumberOfDependents

    # Engineered features 11-12
    total_past_due_count = num_30_59 + num_60_89 + num_90_late
    income_to_debt_ratio = monthly_income / (debt_ratio * 100 + 0.001)

    features = np.array([[
        rev_util,
        age,
        num_30_59,
        debt_ratio,
        monthly_income,
        num_open_credit,
        num_90_late,
        num_real_estate,
        num_60_89,
        num_dependents,
        total_past_due_count,
        income_to_debt_ratio,
    ]])

    return features


@router.post("/predict", response_model=PredictResponse)
async def predict(input_data: PredictRequest):
    try:
        features = _build_feature_vector(input_data)
        probability = float(model.predict_proba(features)[0][1])
        prediction = int(model.predict(features)[0])

        if probability < 0.3:
            risk_level = "Low"
        elif probability <= 0.7:
            risk_level = "Medium"
        else:
            risk_level = "High"

        return PredictResponse(
            prediction=prediction,
            probability=probability,
            risk_level=risk_level,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input data: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during prediction")


@router.get("/model-metrics")
async def get_model_metrics():
    try:
        with open(_METRICS_PATH) as f:
            metrics = json.load(f)
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/feature-importance")
async def get_feature_importance():
    try:
        with open(_TOP_FEATURES_PATH) as f:
            features = json.load(f)
        return features
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
