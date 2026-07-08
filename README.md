# NPA (Non-Performing Asset) Loan Default Prediction

A machine learning project that predicts whether a loan will become a Non-Performing Asset (NPA) using a trained Random Forest model. Built with Python, scikit-learn, and Streamlit for an interactive web interface.

## 📊 Project Overview

This project uses the **"Give Me Some Credit"** dataset from Kaggle to predict loan defaults. The model analyzes 10 features to determine if a borrower is likely to default within 2 years.

### Target Variable
- **1** = NPA (loan defaulted)
- **0** = Performing loan (current on payments)

### Features Used
| Feature | Description |
|---------|-------------|
| RevolvingUtilizationOfUnsecuredLines | Credit line utilization ratio (0-1) |
| age | Borrower's age in years |
| NumberOfTime30-59DaysPastDueNotWorse | Times 30-59 days late (not worse) |
| DebtRatio | Monthly debt payments / income |
| MonthlyIncome | Monthly income in dollars |
| NumberOfOpenCreditLinesAndLoans | Total open credit lines |
| NumberOfTimes90DaysLate | Times 90+ days late |
| NumberRealEstateLoansOrLines | Real estate loans/lines |
| NumberOfTime60-89DaysPastDueNotWorse | Times 60-89 days late |
| NumberOfDependents | Number of dependents |

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```
### OR
```bash
python -m pip install -r requirements.txt
```

### 2. Download Dataset
Download `data/cs-training.csv` from the [Give Me Some Credit Kaggle competition](https://www.kaggle.com/c/GiveMeSomeCredit/data) and place it in the project directory.

### 3. Train the Model
```bash
python npa_prediction.py
```
This creates `model.pkl` (saved model) and generates visualization reports.

### 4. Run the Web App
```bash
streamlit run app.py
```
The app opens in your browser at `http://localhost:8501`

## 📁 Project Files

```
ML project/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── npa_prediction.py         # Training script
├── app.py                    # Streamlit web application
├── model.pkl                 # Saved trained model (generated)
├── data/cs-training.csv           # Dataset (downloaded)
├── class_balance.png         # Class distribution chart (generated)
├── confusion_matrix.png      # Model performance (generated)
├── feature_importance.png    # Top features chart (generated)
└── roc_curve.png             # ROC curve visualization (generated)
```

## 🎯 How to Use the Web App

1. **Enter Applicant Details** - Use sliders and number inputs to specify loan characteristics
2. **Click "Predict NPA Risk"** - The model calculates the default probability
3. **View Results** - See risk level, probability, and progress bar
4. **Check Sidebar** - View feature importance to understand key risk factors

### Risk Levels
| Probability | Risk Level | Color |
|-------------|------------|-------|
| < 30% | Low Risk | 🟢 Green |
| 30-70% | Medium Risk | 🟡 Orange |
| > 70% | High Risk | 🔴 Red |

## 🧠 Technical Details

### Model
- **Algorithm**: Random Forest Classifier
- **Estimators**: 200 trees
- **Class Weight**: Balanced (handles imbalanced data)
- **Performance**: ~72% ROC-AUC on test set

### Why Random Forest?
- Handles missing values naturally
- Good with mixed data types
- Provides feature importance
- Robust to outliers
- Works well with imbalanced classes

## 💻 Development Setup

### Requirements
- Python 3.8+
- pip package manager

### Install All Packages
```bash
pip install -r requirements.txt
```

### Manual Installation
```bash
pip install streamlit scikit-learn pandas numpy joblib matplotlib seaborn
```

## 📝 Code Comments

Both `npa_prediction.py` and `app.py` are heavily commented for educational purposes. Key sections include:

- **Data Loading & Cleaning**: Explains handling missing values
- **Model Training**: Covers train/test split and class balancing
- **Feature Engineering**: Documents input ranges and transformations
- **Prediction Logic**: Shows probability thresholds for risk levels

## 🛡️ Important Notes

> **⚠️ Educational Purpose Only**
> 
> This model is for learning/demo purposes only. It should NOT be used for actual credit decisions. Real lending systems require:
> - More sophisticated feature engineering
> - Additional validation and testing
> - Regulatory compliance
> - Human oversight

## 📧 Questions?

For issues or questions, please open a GitHub issue or contact the project maintainer.

---
*Made with ❤️ for ML learning and internship projects*
