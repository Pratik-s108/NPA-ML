"""
NPA (Non-Performing Asset) Prediction Model
Beginner-friendly pipeline - run section by section, understand each step.

Dataset expected: "Give Me Some Credit" from Kaggle (cs-training.csv)
Target column: SeriousDlqin2yrs (1 = defaulted/NPA, 0 = performing loan)

If you're using a different dataset, just change TARGET_COLUMN below.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, roc_curve
)
import joblib  # <-- new import for saving the model

# ---------- CONFIG ----------
DATA_PATH = "data/cs-training.csv"     # your dataset file in data folder
TARGET_COLUMN = "SeriousDlqin2yrs"  # this is the "NPA yes/no" column

# ---------- STEP 1: LOAD DATA ----------
df = pd.read_csv(DATA_PATH)

# Drop unnamed index column if present (common in this dataset)
if "Unnamed: 0" in df.columns:
    df = df.drop(columns=["Unnamed: 0"])

print("Shape of data (rows, columns):", df.shape)
print("\nColumn names:\n", df.columns.tolist())
print("\nFirst 5 rows:\n", df.head())

# ---------- STEP 2: EXPLORE DATA ----------
print("\nMissing values per column:\n", df.isnull().sum())

print("\nTarget class balance (0 = good loan, 1 = became NPA):")
print(df[TARGET_COLUMN].value_counts())
print(df[TARGET_COLUMN].value_counts(normalize=True) * 100, "% split")

# Visualize class imbalance
plt.figure(figsize=(5, 4))
sns.countplot(x=TARGET_COLUMN, data=df)
plt.title("NPA vs Non-NPA count")
plt.savefig("class_balance.png")
plt.close()

# ---------- STEP 3: CLEAN DATA ----------
# Fill missing values with median (simple, robust approach for beginners)
for col in df.columns:
    if df[col].isnull().sum() > 0:
        df[col] = df[col].fillna(df[col].median())

print("\nMissing values after cleaning:\n", df.isnull().sum().sum(), "total missing")

# ---------- STEP 4: TRAIN-TEST SPLIT ----------
X = df.drop(columns=[TARGET_COLUMN])
y = df[TARGET_COLUMN]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
    # stratify=y keeps the same NPA % in both train and test sets
)

print("\nTrain shape:", X_train.shape, "Test shape:", X_test.shape)

# ---------- STEP 5: BASELINE MODEL - LOGISTIC REGRESSION ----------
log_model = LogisticRegression(max_iter=1000, class_weight="balanced")
# class_weight="balanced" tells the model: "NPA cases are rare, pay extra attention to them"
log_model.fit(X_train, y_train)

log_preds = log_model.predict(X_test)
log_probs = log_model.predict_proba(X_test)[:, 1]

print("\n===== Logistic Regression Results =====")
print(classification_report(y_test, log_preds))
print("ROC-AUC Score:", roc_auc_score(y_test, log_probs))

# ---------- STEP 6: BETTER MODEL - RANDOM FOREST ----------
rf_model = RandomForestClassifier(
    n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1
)
rf_model.fit(X_train, y_train)

rf_preds = rf_model.predict(X_test)
rf_probs = rf_model.predict_proba(X_test)[:, 1]

print("\n===== Random Forest Results =====")
print(classification_report(y_test, rf_preds))
print("ROC-AUC Score:", roc_auc_score(y_test, rf_probs))

# ---------- STEP 7: SAVE THE TRAINED MODEL ----------
joblib.dump(rf_model, "model.pkl")
print("\nSaved trained Random Forest model to model.pkl")

# ---------- STEP 8: CONFUSION MATRIX (Random Forest) ----------
cm = confusion_matrix(y_test, rf_preds)
plt.figure(figsize=(5, 4))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Not NPA", "NPA"], yticklabels=["Not NPA", "NPA"])
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix - Random Forest")
plt.savefig("confusion_matrix.png")
plt.close()

# ---------- STEP 9: FEATURE IMPORTANCE ----------
importances = pd.Series(rf_model.feature_importances_, index=X.columns)
importances = importances.sort_values(ascending=False)

plt.figure(figsize=(8, 6))
importances.plot(kind="barh")
plt.title("Which factors matter most in predicting NPA")
plt.xlabel("Importance score")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("feature_importance.png")
plt.close()

print("\nTop 5 most important features:\n", importances.head())

# ---------- STEP 10: ROC CURVE ----------
fpr, tpr, _ = roc_curve(y_test, rf_probs)
plt.figure(figsize=(5, 5))
plt.plot(fpr, tpr, label=f"Random Forest (AUC = {roc_auc_score(y_test, rf_probs):.2f})")
plt.plot([0, 1], [0, 1], linestyle="--", color="gray")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve")
plt.legend()
plt.savefig("roc_curve.png")
plt.close()

print("\nDone! Check the folder for: class_balance.png, confusion_matrix.png, "
      "feature_importance.png, roc_curve.png, and model.pkl")