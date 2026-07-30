# NPA (Non-Performing Asset) Loan Default Prediction

> Professional banking dashboard for predicting loan default risk using machine learning. Built with Python (FastAPI), React (TypeScript), and SQLAlchemy with SQLite for educational and internship project purposes.

## Technical Stack
- **Backend**: FastAPI (Python 3.11) with SQLAlchemy ORM
- **Database**: SQLite (`npa_prediction.db`)
- **Frontend**: React (TypeScript) with Vite

## 📊 Project Overview

### What is NPA?

**NPA (Non-Performing Asset)** refers to loans or advances that are in default or not generating the expected interest income. In banking terms:
- A loan becomes **NPA** when the borrower fails to make scheduled principal or interest payments for 90+ days
- Banks classify loans as NPAs to indicate credit risk and potential losses
- NPAs reduce bank profitability and capital adequacy

### What is Loan Default?

Loan default occurs when a borrower fails to meet the legal obligations of a loan. This includes:
- Missed monthly payments
- Failure to maintain collateral requirements
- Violation of other loan terms
- Typically happens after 90 days of non-payment

### Why Banks Need Prediction?

Banks use predictive models to:
- **Minimize credit risk** by identifying high-risk applicants before loan approval
- **Reduce financial losses** by flagging potentially problematic loans
- **Automate decision-making** while maintaining regulatory compliance
- **Improve customer experience** by reducing processing time for low-risk applicants
- **Allocate resources efficiently** by focusing manual review on medium/high-risk cases

### Business Problem

Traditional loan evaluation relies heavily on manual underwriting, which is:
- Time-consuming (days to weeks)
- Subjective and inconsistent
- Limited by human capacity to analyze patterns
- Unable to identify complex relationships between risk factors

Machine learning provides data-driven insights to make faster, more accurate lending decisions.

### Real-world Applications

- **Credit Scoring**: Automated risk assessment during loan application
- **Portfolio Monitoring**: Regular review of existing loans for early warning signs
- **Regulatory Compliance**: Ensuring consistent risk assessment across all loans
- **Customer Segmentation**: Tailoring loan products to different risk profiles
- **Capital Planning**: Better provisioning based on predicted default rates

---

## 📁 Dataset

### Give Me Some Credit Dataset

The project uses the **"Give Me Some Credit"** dataset from Kaggle, a widely-used benchmark for credit risk modeling.

| Aspect | Details |
|--------|---------|
| Source | [Kaggle Competition](https://www.kaggle.com/c/GiveMeSomeCredit/data) |
| Records | ~150,000 loan applicants |
| Features | 10 predictor variables |
| Target | SeriousDlqin2yrs (default within 2 years) |

### Target Column

- **1** = NPA (loan defaulted within 2 years)
- **0** = Performing loan (current on payments)

### Feature Descriptions

| Feature | Meaning | Example | Business Importance |
|---------|---------|---------|---------------------|
| **RevolvingUtilizationOfUnsecuredLines** | Credit card utilization ratio | $3,000 used of $10,000 limit = 0.30 | High utilization indicates financial stress |
| **age** | Borrower's age in years | 35 years | Younger applicants have less credit history |
| **NumberOfTime30-59DaysPastDueNotWorse** | Count of 30-59 day late payments | 2 instances in past 2 years | Early warning sign of payment issues |
| **DebtRatio** | Monthly debt payments ÷ Monthly income | $1,500 ÷ $5,000 = 0.30 | Shows debt burden relative to capacity |
| **MonthlyIncome** | Gross monthly income in dollars | $5,000/month | Higher income generally means better repayment ability |
| **NumberOfOpenCreditLinesAndLoans** | Total active credit accounts | Credit cards + loans = 5 accounts | Indicates credit experience and access |
| **NumberOfTimes90DaysLate** | Count of 90+ day late payments | 1 instance in past 2 years | Strong predictor of future default |
| **NumberRealEstateLoansOrLines** | Real estate backed loans | Mortgage + HELOC = 2 loans | Part of overall debt structure |
| **NumberOfTime60-89DaysPastDueNotWorse** | Count of 60-89 day late payments | 1 instance in past 2 years | Serious delinquency indicator |
| **NumberOfDependents** | People financially dependent | Children, elderly parents | Additional financial obligations |

---

## 🔄 Machine Learning Workflow

```mermaid
flowchart TD
    A[Download Dataset] --> B[Load CSV into Pandas]
    B --> C[Data Cleaning & Validation]
    C --> D[Handle Missing Values<br/>Median Imputation]
    D --> E[Train-Test Split<br/>80/20 Stratified]
    E --> F[Train Logistic Regression<br/>Baseline Model]
    E --> G[Train Random Forest<br/>200 Estimators]
    F --> H[Evaluate Models<br/>ROC-AUC, Confusion Matrix]
    G --> H
    H --> I[Select Best Model<br/>Random Forest]
    I --> J[Save model.pkl<br/>Joblib Serialization]
    J --> K[Streamlit Application]
    K --> L[User Input Form]
    L --> M[Create Feature DataFrame]
    M --> N[Load Trained Model]
    N --> O[Random Forest Prediction]
    O --> P[Risk Assessment Card]
    P --> Q[Probability + Recommendation]
```

---

## 🤖 Machine Learning Model

### What is Machine Learning?

Machine Learning is a branch of artificial intelligence where computers learn patterns from data instead of following explicit programming instructions. The system improves automatically through experience, without being explicitly programmed.

### Why Machine Learning for Credit Risk?

1. **Pattern Recognition**: Identifies complex relationships between variables that humans might miss
2. **Scalability**: Can evaluate thousands of applications per second
3. **Consistency**: Same logic applied to every applicant
4. **Adaptability**: Model can be retrained as new data arrives

### Why Random Forest?

Random Forest is ideal for credit risk prediction because:

| Benefit | Explanation |
|---------|-------------|
| **Handles Missing Values** | Doesn't require complete data imputation |
| **Mixed Data Types** | Works with both numerical and categorical features |
| **Feature Importance** | Shows which factors drive decisions |
| **Outlier Robust** | Single extreme values don't dominate predictions |
| **Class Balancing** | Handles imbalanced datasets (few defaults) |
| **Interpretability** | Understandable decision process |

### How Random Forest Works

Random Forest creates hundreds of decision trees:
1. Each tree trained on random subset of data (bootstrap sampling)
2. Each split considers random subset of features
3. Final prediction is majority vote (classification) or average (regression)
4. This ensemble approach reduces overfitting and improves accuracy

### Traditional Programming vs. Machine Learning

| Traditional Programming | Machine Learning |
|-------------------------|------------------|
| Rules are predefined by humans | Patterns learned from data |
| Input + Rules = Output | Input + Output = Learned Rules |
| Easy to debug and explain | Black box, but provides feature importance |
| Brittle with new scenarios | Adapts to changing patterns |
| Manual rule updates | Retrain with new data |

---

## 🔮 Prediction Flow

```
User enters data on web form
        ↓
Python creates DataFrame with feature order
        ↓
Loads trained model.pkl using joblib
        ↓
Random Forest model predicts probability
        ↓
App maps probability to risk categories:
   • < 30% → Low Risk
   • 30-70% → Medium Risk
   • > 70% → High Risk
        ↓
Display styled result card to user
```

### Step-by-Step Explanation

1. **User enters data**: Borrower information is collected via Streamlit form
2. **DataFrame creation**: Input is converted to pandas DataFrame matching training format
3. **Model loading**: Pre-trained `model.pkl` is loaded into memory
4. **Probability prediction**: `predict_proba()` returns probability of NPA (class 1)
5. **Risk categorization**: Probability mapped to business-appropriate risk levels
6. **Recommendation generation**: Text-based guidance for loan officers
7. **UI display**: Formatted cards show probability, risk level, and recommendations

---

## 📂 Project Files

| File | Purpose |
|------|---------|
| **app.py** | Streamlit web application for prediction dashboard |
| **npa_prediction.py** | Training script - loads data, trains models, saves outputs |
| **model.pkl** | Serialized Random Forest model (ready for prediction) |
| **requirements.txt** | Python package dependencies with versions |
| **README.md** | Project documentation (this file) |
| **cs-training.csv** | Kaggle credit dataset in data/ folder |
| **class_balance.png** | Bar chart showing NPA vs non-NPA distribution |
| **confusion_matrix.png** | Model performance visualization |
| **feature_importance.png** | Horizontal bar chart of top risk factors |
| **roc_curve.png** | ROC curve showing model discrimination ability |

---

## 🚀 How to Run the Web App

Follow these steps to run the NPA Prediction Dashboard locally:

### 1. Install Dependencies

Ensure Python 3.8+ is installed. Install all required packages:

```bash
pip install -r requirements.txt
```

*Includes:*
- `streamlit`
- `scikit-learn`
- `pandas`
- `numpy`
- visualisation libraries

### 2. Launch the App
## 1. Install Streamlit (if not already installed):
pip install streamlit
2. Verify Installation:
streamlit --version
2. This should show your installed version (e.g., streamlit 1.24.0).
3. Ensure Virtual Environment is Activated (if using one):
  - On Windows: venv\Scripts\activate
  - On macOS/Linux: source venv/bin/activate
4. Add Streamlit to PATH (if needed):
  - Locate the streamlit executable (e.g., C:\Users\ASUS\AppData\Local\Programs\Python\Python39\Scripts\streamlit.exe).
  - Add this path to your system’s Environment Variables > Path.

##  🧪 Test the Fix

Run:
streamlit run app.py
This should launch your app in a browser at http://localhost:8501.
```bash
streamlit run app.py
```

This will launch the dashboard in your default browser at `http://localhost:8501`.

### 3. Dataset Requirement

- Place the `cs-training.csv` file in the `data/` folder.
- Download from [Kaggle's "Give Me Some Credit" competition](https://www.kaggle.com/c/GiveMeSomeCredit/data).

---

### 🧪 Example Output Interpretation

| Risk Level | Probability Range | Recommendation |
|------------|-------------------|----------------|
| 🟢 **Low Risk** | < 30% | Loan can be considered after standard verification |
| 🟡 **Medium Risk** | 30–70% | Requires manual review by senior credit analyst |
| 🔴 **High Risk** | > 70% | Additional verification, collateral, or guarantor may be required |

---

## 📚 Python Libraries

| Library | Purpose |
|---------|---------|
| **Pandas** | Data manipulation and DataFrame operations |
| **NumPy** | Numerical computations and array operations |
| **Scikit-learn** | Machine learning algorithms (Random Forest, LR, metrics) |
| **Joblib** | Efficient model serialization/deserialization |
| **Matplotlib** | Basic plotting and visualization |
| **Seaborn** | Statistical visualizations and heatmaps |
| **Streamlit** | Web application framework for ML apps |

### Why These Libraries?

- **Pandas + NumPy**: Industry standard for data processing
- **Scikit-learn**: Reliable, well-documented ML implementations
- **Joblib**: Faster save/load than pickle for sklearn models
- **Matplotlib + Seaborn**: Combined for both simple and advanced charts
- **Streamlit**: Rapid prototyping for ML dashboards, no frontend required

---

## 📈 Model Evaluation

### Accuracy

Proportion of correct predictions (both default and non-default). Can be misleading with imbalanced data.

### Precision

Of all predicted defaults, how many actually defaulted? Critical for avoiding false alarms.

### Recall (Sensitivity)

Of all actual defaults, how many did we catch? Important for minimizing missed defaults.

### F1 Score

Harmonic mean of precision and recall. Balanced measure for imbalanced datasets.

### Confusion Matrix

| | Predicted: No Default | Predicted: Default |
|---|---|---|
| **Actual: No Default** | True Negatives | False Positives |
| **Actual: Default** | False Negatives | True Positives |

### ROC Curve

Plots True Positive Rate vs False Positive Rate at different probability thresholds. Shows model discrimination.

### ROC-AUC

Area under ROC curve. Interpretation:
- **0.5** = Random guessing
- **0.7-0.8** = Acceptable
- **0.8-0.9** = Excellent
- **0.9+** = Outstanding

### Why ROC-AUC for Imbalanced Data?

- Insensitive to class distribution changes
- Measures ranking quality, not absolute predictions
- Perfect for credit risk where defaults are rare (~20% in this dataset)

---

## 🔑 Feature Importance

### What is Feature Importance?

Feature importance measures how much each input variable contributes to model predictions. Higher values = more influence on the decision.

### How Random Forest Calculates Importance?

1. For each tree, track how much each feature reduces impurity (Gini/entropy)
2. Average across all trees
3. Normalize to sum to 1.0

### Why Feature Importance Matters

- **Explainability**: Understand which factors drive predictions
- **Regulatory**: Required for fair lending compliance
- **Trust**: Builds confidence in model decisions
- **Improvement**: Identifies areas for data collection focus

### Top Risk Factors in This Model

1. **NumberOfTimes90DaysLate** - Serious delinquency is strongest predictor
2. **RevolvingUtilizationOfUnsecuredLines** - Credit card behavior reflects stress
3. **DebtRatio** - High debt relative to income increases risk
4. **NumberOfTime30-59DaysPastDueNotWorse** - Early payment issues matter
5. **MonthlyIncome** - Affects repayment capacity

---

## 🖥️ UI Component Guide

### Title Section

**Purpose**: Clear identification of the application's function
- Professional banking icon (🏦) for visual context
- Large, readable heading for immediate understanding

### Sidebar (Left Panel)

**Purpose**: Continuous model insights and workflow reference
- **Feature Importance Chart**: Shows which variables the model considers important
- **Workflow Diagram**: Visual overview of the ML pipeline
- Helps users understand model logic

### Applicant Information Form

**Purpose**: Collect borrower data for prediction
- **Two-column layout**: Efficient use of screen space
- **Sliders for counts**: Intuitive for integer values
- **Number inputs for ratios**: Precise entry for decimals
- **Valid ranges**: Prevent unrealistic inputs

### Input Explanations

**Purpose**: Education and transparency for each feature
- **Expanders**: Click to learn about each input
- **Meaning**: Plain language definition
- **Example**: Concrete scenario for understanding
- **Why it matters**: Business relevance
- **Model usage**: Technical context

### Predict Button

**Purpose**: Trigger risk assessment
- Large, prominent styling
- Primary action color (blue)
- Loading state for responsiveness

### Risk Assessment Result Card

**Purpose**: Clear, actionable risk output
- **Risk Level**: Color-coded badge (green/orange/red)
- **Probability**: Exact percentage for precision
- **Business Meaning**: Plain language interpretation
- **Recommendation**: Actionable guidance for loan officers

### Progress Bar

**Purpose**: Visual risk score indicator
- Shows probability on 0-100 scale
- Reinforces risk level with color

### Input Summary

**Purpose**: Transparency and audit trail
- Shows exactly what was submitted
- Expandable to reduce clutter
- Review capability for users

### Footer

**Purpose**: Legal disclaimer and attribution
- Clarifies educational/demo use
- Credit for open-source libraries
- Professional touch

---

## ❓ Frequently Asked Questions

### What is NPA?

> **Answer**: Non-Performing Asset is a loan that's in default (typically 90+ days overdue). Banks classify loans as NPAs to identify credit risk and potential losses.

### What is Loan Default?

> **Answer**: When a borrower fails to make scheduled loan payments. It becomes "serious" after 90 days of non-payment.

### Why Random Forest?

> **Answer**: Random Forest handles mixed data types, provides feature importance, is robust to outliers, and works well with imbalanced datasets like credit risk where defaults are rare.

### What is model.pkl?

> **Answer**: A serialized (saved) Random Forest model file. It contains the trained model weights and structure, ready to make predictions without retraining.

### Why Joblib?

> **Answer**: Joblib is optimized for large numpy arrays and scikit-learn models. It's faster and more efficient than standard pickle for ML model serialization.

### Why Streamlit?

> **Answer**: Streamlit allows rapid creation of interactive web apps for ML models without frontend development. Perfect for prototyping and presentations.

### How does prediction work?

> **Answer**: The app loads the trained model, converts user input to a DataFrame, calls predict_proba() for default probability, then maps to risk levels based on thresholds (30% and 70%).

### How is the model trained?

> **Answer**: The training script loads the Kaggle dataset, handles missing values with median imputation, splits data 80/20, trains both Logistic Regression and Random Forest, selects Random Forest for better performance, and saves to model.pkl.

### Difference between Logistic Regression and Random Forest?

> **Answer**: Logistic Regression is linear, interpretable, and fast. Random Forest captures non-linear patterns, handles interactions automatically, and provides feature importance, but is less interpretable.

### Why use predict_proba()?

> **Answer**: predict_proba() returns probabilities instead of hard classifications. This allows flexible risk thresholds and nuanced decision-making rather than binary yes/no.

### What is Feature Importance?

> **Answer**: A measure of how much each input variable influences model predictions. Calculated by tracking impurity reduction across all decision trees in the forest.

### What is ROC-AUC?

> **Answer**: Area under the ROC curve. Measures the model's ability to distinguish between classes. Values near 1.0 indicate excellent discrimination, 0.5 means random guessing.

### What improvements can be made?

> **Answer**: SHAP explainability, ensemble methods (XGBoost/LightGBM), hyperparameter tuning, additional features, database integration, authentication, cloud deployment, and CI/CD pipeline for automated retraining.

---

## 📁 Project Folder Structure

```text
NPA-Prediction/
│
├── app.py                     # Streamlit web dashboard
├── npa_prediction.py          # Model training script
├── model.pkl                  # Saved Random Forest model
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation (this file)
│
├── data/
│   └── cs-training.csv        # Training dataset from Kaggle
│
├── class_balance.png          # Class distribution visualization
├── confusion_matrix.png       # Model evaluation chart
├── feature_importance.png     # Top risk factors chart
└── roc_curve.png              # ROC-AUC performance chart
```

### Folder Organization

| Folder/File | Description |
|-------------|-------------|
| **Root Files** | Main application code and model |
| **data/** | Dataset storage (excluded from version control if large) |
| **\*.png** | Generated visualizations for reports |

---

## 🚀 Future Improvements

### ML Enhancements

| Improvement | Benefit |
|-------------|---------|
| **SHAP Explainability** | Per-prediction feature contributions |
| **XGBoost/LightGBM** | Potentially better performance |
| **Hyperparameter Tuning** | Optimize model through grid search |
| **Cross-Validation** | More robust performance estimates |
| **Ensemble Methods** | Combine multiple model predictions |

### Application Features

| Improvement | Benefit |
|-------------|---------|
| **Loan Approval Module** | Complete workflow from prediction to decision |
| **User Authentication** | Secure access for banking staff |
| **Database Integration** | Store predictions and audit trail |
| **Batch Prediction** | Upload CSV for multiple assessments |
| **PDF Reports** | Exportable risk assessment documents |

### Deployment & Infrastructure

| Improvement | Benefit |
|-------------|---------|
| **Docker Containerization** | Consistent deployment across environments |
| **CI/CD Pipeline** | Automated testing and deployment |
| **AWS/GCP Deployment** | Cloud hosting for production use |
| **API Endpoint** | RESTful service for other applications |
| **Monitoring & Logging** | Production observability |

### Advanced Analytics

| Improvement | Benefit |
|-------------|---------|
| **Time Series Analysis** | Trend monitoring over time |
| **Portfolio Stress Testing** | Economic scenario modeling |
| **Regulatory Reporting** | Compliance automation |
| **Bias Detection** | Fair lending compliance |
| **A/B Testing** | Compare model versions |

---

## 🛡️ Important Notes

> **⚠️ Educational Purpose Only**

This model is for learning/demo purposes only. It should NOT be used for actual credit decisions. Real lending systems require:
- More sophisticated feature engineering
- Additional validation and testing
- Regulatory compliance (Fair Lending, Basel III)
- Human oversight and governance
- Audit trails and explainability
- Regular model monitoring and recalibration

---

*Featuring professional UI design and comprehensive documentation for project presentation*
