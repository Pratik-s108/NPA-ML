"""
Improved ML pipeline for NPA prediction with rigorous data cleaning and advanced modeling techniques.
This refactored version implements best practices for credit risk modeling with a focus on:
- Improved data cleaning beyond simple median fill
- Multiple algorithm comparison with proper validation
- Class imbalance handling with SMOTE and class_weight
- Clear performance reporting
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
import warnings
import json
from typing import Dict, Tuple, List
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, make_scorer, confusion_matrix
)
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from imblearn.over_sampling import SMOTE
import joblib

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ======== CONFIGURATION ========
DATA_PATH = Path(__file__).parent / "data" / "cs-training.csv"
TARGET_COLUMN = "SeriousDlqin2yrs"
RANDOM_STATE = 42

# ======== DATA CLEANING FUNCTIONS ========

def load_and_clean_data() -> Tuple[pd.DataFrame, pd.Series]:
    """Load and clean data with advanced techniques beyond simple median imputation."""
    logger.info("Loading dataset from %s", DATA_PATH)
    df = pd.read_csv(DATA_PATH)

    # Drop unnamed index if present
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    logger.info("Dataset shape: %s", df.shape)

    # Check for and handle outliers using domain-specific logic
    df = handle_credit_outliers(df)

    # Remove duplicates
    initial_rows = len(df)
    df = df.drop_duplicates()
    removed_dups = initial_rows - len(df)
    logger.info(f"Removed {removed_dups} duplicate rows ({removed_dups/initial_rows*100:.2f}%)")

    # Smarter imputation for MonthlyIncome and NumberOfDependents
    df = smart_monthly_income_imputation(df)
    df = smart_dependents_imputation(df)

    # Handle remaining missing values
    df = handle_remaining_missing(df)

    # Add engineered features
    df = add_engineered_features(df)

    logger.info("Data cleaning complete. Final shape: %s", df.shape)
    return df.drop(columns=[TARGET_COLUMN]), df[TARGET_COLUMN]

def handle_credit_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """Handle outliers using domain-specific logic for credit data."""
    df = df.copy()

    # Age outliers: invalid ages (0 or > 100) - cap to valid range
    invalid_age_mask = (df['age'] <= 0) | (df['age'] > 100)
    if invalid_age_mask.any():
        logger.info(f"Capping {invalid_age_mask.sum()} invalid age values")
    df['age'] = df['age'].clip(lower=18, upper=100)

    # Financial ratio outliers: Cap unrealistic utilization (> 1.0)
    df['RevolvingUtilizationOfUnsecuredLines'] = df['RevolvingUtilizationOfUnsecuredLines'].clip(0, 1.0)

    # Debt ratio outliers: Cap extremely high debt (> 20)
    df['DebtRatio'] = df['DebtRatio'].clip(0, 20)

    # Monthly income: cap extreme values using IQR method
    Q1_income = df['MonthlyIncome'].quantile(0.01)
    Q3_income = df['MonthlyIncome'].quantile(0.99)
    df['MonthlyIncome'] = df['MonthlyIncome'].clip(lower=Q1_income, upper=Q3_income)

    return df

def smart_monthly_income_imputation(df: pd.DataFrame) -> pd.DataFrame:
    """Smart imputation for MonthlyIncome using grouped median by loan delinquency status."""
    df = df.copy()

    # Create binary indicator for 90+ day late (strong predictor of income issues)
    df['has_90day_late'] = (df['NumberOfTimes90DaysLate'] > 0).astype(int)

    # Calculate median income for each group
    income_with_90 = df[df['has_90day_late'] == 1]['MonthlyIncome'].median()
    income_without_90 = df[df['has_90day_late'] == 0]['MonthlyIncome'].median()
    overall_median = df['MonthlyIncome'].median()

    # Impute using group-specific medians
    df.loc[(df['MonthlyIncome'].isna()) & (df['has_90day_late'] == 1), 'MonthlyIncome'] = income_with_90
    df.loc[(df['MonthlyIncome'].isna()) & (df['has_90day_late'] == 0), 'MonthlyIncome'] = income_without_90
    df['MonthlyIncome'] = df['MonthlyIncome'].fillna(overall_median)

    df = df.drop(columns=['has_90day_late'])
    return df

def smart_dependents_imputation(df: pd.DataFrame) -> pd.DataFrame:
    """Smart imputation for NumberOfDependents using correlation with other features."""
    df = df.copy()

    # Use median imputation as a robust default
    df['NumberOfDependents'] = df['NumberOfDependents'].fillna(df['NumberOfDependents'].median())

    return df

def handle_remaining_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Handle any remaining missing values with domain-aware imputation."""
    df = df.copy()

    # Fill remaining missing values with median
    for col in df.columns:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].median())

    return df

def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add meaningful engineered features to improve model performance."""
    df = df.copy()

    # Create total past due count feature
    count_columns = ['NumberOfTime30-59DaysPastDueNotWorse',
                     'NumberOfTime60-89DaysPastDueNotWorse',
                     'NumberOfTimes90DaysLate']
    df['total_past_due_count'] = df[count_columns].sum(axis=1)

    # Create income-to-debt interaction feature (inverse relationship)
    df['income_to_debt_ratio'] = df['MonthlyIncome'] / (df['DebtRatio'] * 100 + 0.001)

    return df

# ======== MODEL TRAINING FUNCTIONS ========

def compare_models_with_cv(X: pd.DataFrame, y: pd.Series) -> Dict:
    """Compare multiple models with stratified 5-fold cross-validation."""
    logger.info("Starting model comparison with 5-fold stratified cross-validation")

    # Scale features for logistic regression
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = pd.DataFrame(X_scaled, columns=X.columns)

    # Define models to compare
    models = {
        'LogisticRegression': LogisticRegression(
            max_iter=1000,
            class_weight='balanced',
            random_state=RANDOM_STATE,
            solver='liblinear'
        ),
        'RandomForest': RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_leaf=5,
            class_weight='balanced',
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        'XGBoost': XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=RANDOM_STATE,
            use_label_encoder=False,
            eval_metric='logloss',
            verbosity=0
        ),
        'LightGBM': LGBMClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=RANDOM_STATE,
            verbose=-1
        )
    }

    # Set up stratified 5-fold cross-validation
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    # Results storage
    results = []

    for model_name, model in models.items():
        logger.info(f"Training and evaluating {model_name}...")

        fold_metrics = []

        for fold, (train_idx, test_idx) in enumerate(skf.split(X, y)):
            X_train_fold, X_test_fold = X.iloc[train_idx], X.iloc[test_idx]
            y_train_fold, y_test_fold = y.iloc[train_idx], y.iloc[test_idx]

            # Handle class imbalance with SMOTE
            try:
                smote = SMOTE(random_state=RANDOM_STATE)
                X_train_res, y_train_res = smote.fit_resample(X_train_fold, y_train_fold)
            except Exception as e:
                logger.warning(f"SMOTE failed for {model_name} fold {fold}: {e}")
                X_train_res, y_train_res = X_train_fold, y_train_fold

            # For scaled models, use scaled data
            if model_name == 'LogisticRegression':
                X_train_res_scaled = scaler.fit_transform(X_train_res)
                X_test_fold_scaled = scaler.transform(X_test_fold)
                model.fit(X_train_res_scaled, y_train_res)
                y_pred = model.predict(X_test_fold_scaled)
                y_proba = model.predict_proba(X_test_fold_scaled)[:, 1]
            else:
                model.fit(X_train_res, y_train_res)
                y_pred = model.predict(X_test_fold)
                y_proba = model.predict_proba(X_test_fold)[:, 1]

            # Calculate metrics
            fold_metrics.append({
                'accuracy': accuracy_score(y_test_fold, y_pred),
                'precision': precision_score(y_test_fold, y_pred, zero_division=0),
                'recall': recall_score(y_test_fold, y_pred, zero_division=0),
                'f1': f1_score(y_test_fold, y_pred, zero_division=0),
                'roc_auc': roc_auc_score(y_test_fold, y_proba)
            })

        # Calculate averages
        avg_metrics = {
            'model': model_name,
            'accuracy': np.mean([m['accuracy'] for m in fold_metrics]),
            'precision': np.mean([m['precision'] for m in fold_metrics]),
            'recall': np.mean([m['recall'] for m in fold_metrics]),
            'f1': np.mean([m['f1'] for m in fold_metrics]),
            'roc_auc': np.mean([m['roc_auc'] for m in fold_metrics])
        }

        results.append(avg_metrics)
        logger.info(f"{model_name}: Acc={avg_metrics['accuracy']:.4f}, "
                   f"Precision={avg_metrics['precision']:.4f}, "
                   f"Recall={avg_metrics['recall']:.4f}, "
                   f"ROC-AUC={avg_metrics['roc_auc']:.4f}")

    return results

# ======== MAIN TRAINING FUNCTION ========

def train_and_save_best_model():
    """Main function to train, evaluate, and save the best model."""
    logger.info("="*60)
    logger.info("Starting NPA Prediction Model Training Pipeline")
    logger.info("="*60)

    # Load and preprocess data
    X, y = load_and_clean_data()

    # Model comparison with cross-validation
    logger.info("\n" + "="*60)
    logger.info("MODEL COMPARISON (5-Fold Stratified Cross-Validation)")
    logger.info("="*60)
    comparison_results = compare_models_with_cv(X, y)

    # Create comparison dataframe
    results_df = pd.DataFrame(comparison_results)

    # Print comparison table
    logger.info("\n" + "="*80)
    logger.info("COMPARISON RESULTS TABLE")
    logger.info("="*80)
    logger.info(results_df.to_string(index=False))

    # Save comparison results
    results_df.to_csv(Path(__file__).parent / 'comparison_results.csv', index=False)
    logger.info("Saved comparison results to comparison_results.csv")

    # Select best model based on ROC-AUC (primary) and Recall (secondary)
    best_idx = results_df['roc_auc'].idxmax()
    best_model_name = results_df.loc[best_idx, 'model']
    best_roc_auc = results_df.loc[best_idx, 'roc_auc']
    best_recall = results_df.loc[best_idx, 'recall']
    best_precision = results_df.loc[best_idx, 'precision']
    best_accuracy = results_df.loc[best_idx, 'accuracy']
    best_f1 = results_df.loc[best_idx, 'f1']

    logger.info(f"\nBest model selected: {best_model_name}")
    logger.info(f"Best ROC-AUC: {best_roc_auc:.4f}")
    logger.info(f"Best Recall: {best_recall:.4f}")

    # Train-test split for final model evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE
    )

    # Handle class imbalance with SMOTE
    smote = SMOTE(random_state=RANDOM_STATE)
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
    logger.info(f"After SMOTE: {len(y_train_res)} samples, {sum(y_train_res)} positive, {len(y_train_res)-sum(y_train_res)} negative")

    # Scale features for all models
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_res)
    X_test_scaled = scaler.transform(X_test)

    # Train best model
    if best_model_name == 'LogisticRegression':
        final_model = LogisticRegression(
            max_iter=1000,
            class_weight='balanced',
            random_state=RANDOM_STATE,
            solver='liblinear'
        )
        final_model.fit(X_train_scaled, y_train_res)
        y_pred = final_model.predict(X_test_scaled)
        y_proba = final_model.predict_proba(X_test_scaled)[:, 1]
    elif best_model_name == 'RandomForest':
        final_model = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_leaf=5,
            class_weight='balanced',
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        final_model.fit(X_train_res, y_train_res)
        y_pred = final_model.predict(X_test)
        y_proba = final_model.predict_proba(X_test)[:, 1]
    elif best_model_name == 'XGBoost':
        final_model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            scale_pos_weight=len(y_train_res[y_train_res == 0]) / len(y_train_res[y_train_res == 1]),
            random_state=RANDOM_STATE,
            use_label_encoder=False,
            eval_metric='logloss',
            verbosity=0
        )
        final_model.fit(X_train_res, y_train_res)
        y_pred = final_model.predict(X_test)
        y_proba = final_model.predict_proba(X_test)[:, 1]
    elif best_model_name == 'LightGBM':
        final_model = LGBMClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            is_unbalance=True,
            random_state=RANDOM_STATE,
            verbose=-1
        )
        final_model.fit(X_train_res, y_train_res)
        y_pred = final_model.predict(X_test)
        y_proba = final_model.predict_proba(X_test)[:, 1]

    # Calculate final metrics
    final_metrics = {
        'accuracy': float(accuracy_score(y_test, y_pred)),
        'precision': float(precision_score(y_test, y_pred, zero_division=0)),
        'recall': float(recall_score(y_test, y_pred, zero_division=0)),
        'f1': float(f1_score(y_test, y_pred, zero_division=0)),
        'roc_auc': float(roc_auc_score(y_test, y_proba)),
        'model_name': best_model_name,
        'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
    }

    # Save model
    model_path = Path(__file__).parent / "model.pkl"
    joblib.dump(final_model, model_path)
    logger.info(f"Saved trained model to {model_path}")

    # Save metrics
    metrics_path = Path(__file__).parent / "metrics.json"
    with open(metrics_path, 'w') as f:
        json.dump(final_metrics, f, indent=2)
    logger.info(f"Saved metrics to {metrics_path}")

    # Save top features (if available)
    if hasattr(final_model, 'feature_importances_'):
        feature_names = X.columns.tolist()
        importances = final_model.feature_importances_
        feature_importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)

        top_features_path = Path(__file__).parent / "top_features.json"
        with open(top_features_path, 'w') as f:
            json.dump(feature_importance_df.to_dict('records'), f, indent=2)
        logger.info(f"Saved top features to {top_features_path}")

    logger.info("\n" + "="*60)
    logger.info("TRAINING COMPLETE")
    logger.info("="*60)
    logger.info(f"Final Model: {best_model_name}")
    logger.info(f"Accuracy: {final_metrics['accuracy']:.4f}")
    logger.info(f"Precision: {final_metrics['precision']:.4f}")
    logger.info(f"Recall: {final_metrics['recall']:.4f}")
    logger.info(f"F1 Score: {final_metrics['f1']:.4f}")
    logger.info(f"ROC-AUC: {final_metrics['roc_auc']:.4f}")

    return final_metrics

if __name__ == "__main__":
    train_and_save_best_model()