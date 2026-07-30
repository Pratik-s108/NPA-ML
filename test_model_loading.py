import joblib
import pandas as pd
import numpy as np
from pathlib import Path

print("=== Testing Model Loading ===")

# Test 1: Load model.pkl (the one backend expects)
print("\n1. Loading model.pkl:")
model_path = Path("/c/Users/ASUS/Desktop/ML project/backend/ml/model.pkl")
if model_path.exists():
    model = joblib.load(model_path)
    print(f"   Model loaded successfully: {type(model)}")
    print(f"   Model type: {type(model).__name__}")
else:
    print(f"   ERROR: {model_path} not found")

# Test 2: Try with a sample row for prediction
print("\n2. Testing prediction on sample data:")

# Create a minimal feature set matching what the model expects
# Based on the training output, we need these columns:
test_features = pd.DataFrame({
    'age': [30],
    'RevolvingUtilizationOfUnsecuredLines': [0.5],
    'DebtRatio': [10],
    'MonthlyIncome': [5000],
    'NumberOfTime30-59DaysPastDueNotWorse': [0],
    'NumberOfTime60-89DaysPastDueNotWorse': [0],
    'NumberOfTimes90DaysLate': [0],
    'NumberOfDependents': [2],
    'total_past_due_count': [0],
    'income_to_debt_ratio': [50]
})

# Check if model supports predict_proba for probability prediction
if hasattr(model, 'predict_proba'):
    try:
        prediction = model.predict(test_features)
        probability = model.predict_proba(test_features)
        print(f"   Prediction: {prediction[0]}")
        print(f"   Prediction probability: {probability[0]}")
        print(f"   Max probability: {max(probability[0]):.4f}")
    except Exception as e:
        print(f"   Prediction failed: {e}")
else:
    print(f"   Model does not have predict_proba method")

# Test 3: Check model attributes
print("\n3. Model attributes:")
if hasattr(model, 'feature_importances_'):
    print(f"   Has feature_importances_: Yes")
if hasattr(model, 'coef_'):
    print(f"   Has coef_: Yes")
if hasattr(model, 'n_features_in_'):
    print(f"   n_features_in_: {model.n_features_in_}")

print("\n=== Model Loading Test Complete ===")