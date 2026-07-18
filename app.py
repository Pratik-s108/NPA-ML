"""
Streamlit NPA Prediction App - Professional Banking Dashboard
Run locally:
1. Install dependencies: pip install -r requirements.txt
2. Run the app: streamlit run app.py

This app loads a pre-trained Random Forest model (model.pkl) and predicts
whether a loan applicant is likely to become a Non-Performing Asset (NPA)
based on the "Give Me Some Credit" dataset features.
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------------------
# Load the trained model
# ---------------------------
@st.cache_resource
def load_model():
    return joblib.load("model.pkl")

model = load_model()

# Feature names (must match the training dataset)
FEATURES = [
    "RevolvingUtilizationOfUnsecuredLines",
    "age",
    "NumberOfTime30-59DaysPastDueNotWorse",
    "DebtRatio",
    "MonthlyIncome",
    "NumberOfOpenCreditLinesAndLoans",
    "NumberOfTimes90DaysLate",
    "NumberRealEstateLoansOrLines",
    "NumberOfTime60-89DaysPastDueNotWorse",
    "NumberOfDependents"
]

# Sensible min/max/default values for each feature (based on dataset statistics)
FEATURE_RANGES = {
    "RevolvingUtilizationOfUnsecuredLines": (0.0, 1.0, 0.3),          # utilization ratio 0-1
    "age": (18, 100, 35),                                            # age in years
    "NumberOfTime30-59DaysPastDueNotWorse": (0, 20, 0),              # count of 30-59 days past due
    "DebtRatio": (0.0, 10.0, 0.3),                                   # debt to income ratio
    "MonthlyIncome": (0, 20000, 5000),                               # monthly income in dollars
    "NumberOfOpenCreditLinesAndLoans": (0, 30, 5),                   # open credit lines/loans
    "NumberOfTimes90DaysLate": (0, 20, 0),                           # count of 90 days late
    "NumberRealEstateLoansOrLines": (0, 10, 1),                      # real estate loans/lines
    "NumberOfTime60-89DaysPastDueNotWorse": (0, 20, 0),              # count of 60-89 days past due
    "NumberOfDependents": (0, 10, 0)                                 # number of dependents
}

# Feature explanations for beginner-friendly tooltips
FEATURE_EXPLANATIONS = {
    "RevolvingUtilizationOfUnsecuredLines": """
    **Meaning:** Percentage of available credit currently being used.

    **Example:**
    Credit Limit = $10,000
    Current Usage = $3,000
    Utilization = 3,000 / 10,000 = 0.30 (30%)

    **Why it matters:**
    Higher utilization indicates greater reliance on credit and financial stress.
    People using most of their available credit are more likely to miss payments.

    **How the model uses it:**
    The Random Forest model identifies utilization as one of the top predictors.
    Values above 0.7 significantly increase default probability.
    """,

    "age": """
    **Meaning:** Borrower's age in years.

    **Example:**
    A 25-year-old applicant vs. a 55-year-old applicant.

    **Why it matters:**
    Very young applicants (under 25) may have limited credit history.
    Older applicants (over 65) may have fixed incomes but more stable employment.
    The model finds middle-aged applicants (30-50) often have optimal risk profiles.

    **How the model uses it:**
    Age helps the model assess life stage and financial stability patterns.
    """,

    "NumberOfTime30-59DaysPastDueNotWorse": """
    **Meaning:** Number of times payments were 30-59 days late (but not worse).

    **Example:**
    If you were late on your credit card payment twice in the past two years,
    this value would be 2.

    **Why it matters:**
    Even minor delinquencies indicate potential financial management issues.
    Multiple 30-59 day late payments often precede more serious delinquencies.

    **How the model uses it:**
    This feature captures early warning signs of payment difficulties.
    Each additional late payment increases the predicted default risk.
    """,

    "DebtRatio": """
    **Meaning:** Monthly debt payments divided by monthly income.

    **Example:**
    Monthly Income = $5,000
    Monthly Debt Payments = $1,500
    Debt Ratio = 1,500 / 5,000 = 0.30 (30%)

    **Why it matters:**
    Shows what portion of income is already committed to debt payments.
    Higher ratios mean less money available for new loan payments and living expenses.

    **How the model uses it:**
    The model identifies debt ratio as a critical risk factor.
    Values above 0.40-0.50 substantially increase default probability.
    """,

    "MonthlyIncome": """
    **Meaning:** Borrower's gross monthly income in dollars.

    **Example:**
    $3,000/month (part-time work) vs. $8,000/month (professional salary).

    **Why it matters:**
    Higher income generally provides better ability to repay loans.
    However, the model considers income alongside debt obligations (Debt Ratio).

    **How the model uses it:**
    Income helps assess repayment capacity.
    Very low income increases risk, but extremely high income
    doesn't necessarily reduce risk if debt levels are also high.
    """,

    "NumberOfOpenCreditLinesAndLoans": """
    **Meaning:** Total number of open credit accounts (credit cards, loans, etc.).

    **Example:**
    2 credit cards + 1 car loan + 1 mortgage = 4 open credit lines.

    **Why it matters:**
    Shows credit experience and access to credit.
    Too few lines may indicate limited credit history.
    Too many lines may suggest overextension or reliance on credit.

    **How the model uses it:**
    The model finds a moderate number (3-6 lines) often correlates with lower risk.
    Very high numbers (>10) can increase risk due to potential overextension.
    """,

    "NumberOfTimes90DaysLate": """
    **Meaning:** Number of times payments were 90+ days late (serious delinquency).

    **Example:**
    Missing a car loan payment for 90 days or more counts as one occurrence.

    **Why it matters:**
    90+ day late payments are serious delinquencies that often lead to default.
    This is one of the strongest predictors of future default.

    **How the model uses it:**
    The model weights this feature heavily.
    Any 90+ day late payment significantly increases default probability.
    Multiple occurrences indicate high risk.
    """,

    "NumberRealEstateLoansOrLines": """
    **Meaning:** Number of real estate-backed loans or lines of credit (mortgages, home equity loans).

    **Example:**
    Primary mortgage = 1
    Home equity line of credit = 1
    Total = 2 real estate loans.

    **Why it matters:**
    Real estate loans are typically larger, longer-term obligations.
    Having a mortgage often indicates stability (homeownership).
    However, multiple real estate loans can increase debt burden.

    **How the model uses it:**
    The model considers this alongside other debt obligations.
    Real estate debt is often viewed as "good debt" but still contributes to overall leverage.
    """,

    "NumberOfTime60-89DaysPastDueNotWorse": """
    **Meaning:** Number of times payments were 60-89 days late (but not worse).

    **Example:**
    Being late on a personal loan payment by 75 days counts as one occurrence.

    **Why it matters:**
    Payments 60-89 days late are serious warning signs.
    They indicate emerging financial distress that often progresses to 90+ day delinquency.

    **How the model uses it:**
    Similar to 30-59 day late payments but with higher risk weight.
    Each occurrence increases predicted default probability more than shorter delinquencies.
    """,

    "NumberOfDependents": """
    **Meaning:** Number of people financially dependent on the applicant (children, elderly parents, etc.).

    **Example:**
    Married with two children = 2 dependents.
    Single parent with one child and elderly parent = 2 dependents.

    **Why it matters:**
    More dependents increase monthly expenses and financial obligations.
    Higher dependency ratios can strain household budgets, especially with unexpected expenses.

    **How the model uses it:**
    The model considers dependents as part of overall financial responsibility.
    While not the strongest predictor, it contributes to the complete financial picture.
    """
}

# ---------------------------
# Page configuration
# ---------------------------
st.set_page_config(
    page_title="NPA Prediction Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional banking theme
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-blue: #0066cc;
        --success-green: #28a745;
        --warning-orange: #ffc107;
        --danger-red: #dc3545;
        --light-gray: #f8f9fa;
        --dark-gray: #343a40;
    }

    /* Overall layout */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background-color: white;
    }

    /* Headers */
    h1, h2, h3 {
        color: var(--dark-gray);
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    }

    /* Buttons */
    .stButton>button {
        background-color: var(--primary-blue);
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    .stButton>button:hover {
        background-color: #0052a3;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }

    /* Input fields */
    .stNumberInput>div>div>input, .stSlider>div>div>div>div {
        border-radius: 6px;
        border: 1px solid #dee2e6;
    }

    .stNumberInput>div>div>input:focus, .stSlider>div>div>div>div:focus {
        border-color: var(--primary-blue);
        box-shadow: 0 0 0 2px rgba(0,102,204,0.25);
    }

    /* Metrics and alerts */
    .stAlert {
        border-radius: 8px;
    }

    /* Sidebar */
    .css-1d391kg {
        background-color: var(--light-gray);
    }

    /* Expander */
    .streamlit-expanderHeader {
        font-weight: 600;
        color: var(--primary-blue);
    }

    /* Progress bar */
    .stProgress > div > div > div > div {
        background-color: var(--primary-blue);
    }

    /* Tables */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Title and description
# ---------------------------
st.title("🏦 NPA (Loan Default) Prediction Dashboard")
st.markdown("""
<div style="background-color: #f8f9fa; padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem; border-left: 4px solid var(--primary-blue);">
    <p style="margin: 0; color: #495057; font-size: 1.1rem;">
        Professional banking dashboard for assessing loan default risk.
        Enter applicant details to receive a data-driven risk assessment.
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------------------
# Sidebar: Feature importance and workflow
# ---------------------------
st.sidebar.header("📊 Model Insights")

# Feature importance chart
st.sidebar.subheader("🔑 Key Risk Factors")
importances = pd.Series(model.feature_importances_, index=FEATURES)
importances = importances.sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(8, 6))
importances.plot(kind="barh", ax=ax, color="#0066cc")
ax.set_xlabel("Importance Score", fontsize=10)
ax.set_title("Feature Importance (Random Forest Model)", fontsize=12, fontweight='bold')
plt.tight_layout()
st.sidebar.pyplot(fig)
st.sidebar.caption("Longer bars = stronger influence on prediction")

# Workflow diagram
with st.sidebar.expander("🔄 ML Workflow", expanded=False):
    st.markdown("""
    ```
    Dataset
        ↓
    Data Cleaning
        ↓
    Feature Selection
        ↓
    Random Forest Model
        ↓
    Saved model.pkl
        ↓
    Streamlit Application
        ↓
    User Input
        ↓
    Prediction
        ↓
    Risk Result
    ```
    """)
    st.caption("End-to-end machine learning pipeline")

# ---------------------------
# Input form
# ---------------------------
st.subheader("📋 Applicant Assessment Form")

# Create two columns for a compact layout
col1, col2 = st.columns(2)

input_data = {}
for i, feature in enumerate(FEATURES):
    min_val, max_val, default_val = FEATURE_RANGES[feature]
    # Alternate between columns
    with col1 if i % 2 == 0 else col2:
        # Use slider for integer-like features, number_input for floats
        if feature in ["age", "NumberOfTime30-59DaysPastDueNotWorse",
                       "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate",
                       "NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse",
                       "NumberOfDependents"]:
            input_data[feature] = st.slider(
                label=feature.replace("NumberOfTime", "Times ").replace("NumberOf", "Number of "),
                min_value=int(min_val),
                max_value=int(max_val),
                value=int(default_val),
                step=1,
                help=FEATURE_EXPLANATIONS[feature].split('\n')[0]  # Short hint for tooltip
            )
        else:
            input_data[feature] = st.number_input(
                label=feature.replace("RevolvingUtilizationOfUnsecuredLines", "Credit Utilization Ratio")
                            .replace("DebtRatio", "Debt-to-Income Ratio")
                            .replace("MonthlyIncome", "Monthly Income ($)")
                            .replace("NumberOfOpenCreditLinesAndLoans", "Open Credit Lines/Loans")
                            .replace("NumberRealEstateLoansOrLines", "Real Estate Loans/Lines"),
                min_value=float(min_val),
                max_value=float(max_val),
                value=float(default_val),
                step=0.01 if feature in ["RevolvingUtilizationOfUnsecuredLines", "DebtRatio"] else 1.0,
                format="%.2f" if feature in ["RevolvingUtilizationOfUnsecuredLines", "DebtRatio"] else "%d",
                help=FEATURE_EXPLANATIONS[feature].split('\n')[0]  # Short hint for tooltip
            )

        # Add expandable explanation below each input
        with st.expander(f"ℹ️ Understanding {feature.replace('NumberOfTime', 'Times ').replace('NumberOf', 'Number of ').replace('RevolvingUtilizationOfUnsecuredLines', 'Credit Utilization').replace('DebtRatio', 'Debt-to-Income').replace('MonthlyIncome', 'Income')}", expanded=False):
            st.markdown(FEATURE_EXPLANATIONS[feature])

# Convert to DataFrame in the correct column order
input_df = pd.DataFrame([input_data])[FEATURES]

# ---------------------------
# Prediction button
# ---------------------------
st.markdown("<br>", unsafe_allow_html=True)
if st.button("🔮 Assess Loan Default Risk", type="primary", use_container_width=True):
    # Get probability of class 1 (NPA)
    npa_prob = model.predict_proba(input_df)[0, 1]
    npa_pred = model.predict(input_df)[0]

    # Determine risk level and display
    st.subheader("📊 Risk Assessment Result")

    if npa_prob < 0.3:
        risk_label = "Low Risk"
        risk_emoji = "🟢"
        risk_color = "var(--success-green)"
        outcome = "The applicant has a low probability of default."
        recommendation = "Loan can be considered after standard verification procedures."
    elif npa_prob < 0.7:
        risk_label = "Medium Risk"
        risk_emoji = "🟡"
        risk_color = "var(--warning-orange)"
        outcome = "The applicant shows moderate risk factors requiring attention."
        recommendation = "Requires manual review by senior credit analyst."
    else:
        risk_label = "High Risk"
        risk_emoji = "🔴"
        risk_color = "var(--danger-red)"
        outcome = "The applicant has a high probability of default."
        recommendation = "Additional verification, collateral, or guarantor may be required."

    # Display result with styled cards
    col_result1, col_result2 = st.columns([1, 2])

    with col_result1:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background-color: {risk_color}15; border-radius: 12px; border: 2px solid {risk_color};">
            <div style="font-size: 3.5rem; margin-bottom: 0.5rem;">{risk_emoji}</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {risk_color};">{risk_label}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_result2:
        st.markdown(f"""
        <div style="background-color: white; padding: 1.5rem; border-radius: 12px; border: 1px solid #dee2e6; height: 100%;">
            <h4 style="color: var(--dark-gray); margin-top: 0;">Probability of Default</h4>
            <div style="font-size: 2.5rem; font-weight: 700; text-align: center; margin: 1rem 0; color: var(--primary-blue);">
                {npa_prob:.1%}
            </h4>
            <h4 style="color: var(--dark-gray);">Business Interpretation</h4>
            <p style="color: #495057; line-height: 1.6;">{outcome}</h4>
            <h4 style="color: var(--dark-gray); margin-top: 1.5rem;">Recommendation</h4>
            <p style="color: #495057; line-height: 1.6; font-weight: 500;">{recommendation}</p>
        </div>
        """, unsafe_allow_html=True)

    # Progress bar for risk visualization
    st.progress(int(npa_prob * 100))
    st.caption(f"Risk Score: {npa_prob:.1%} | Thresholds: Low (<30%) | Medium (30-70%) | High (>70%)")

    # Show input summary
    with st.expander("🔍 Review Submitted Information", expanded=False):
        st.dataframe(
            input_df.T.rename(columns={0: "Value"}),
            use_container_width=True
        )

# ---------------------------
# Footer
# ---------------------------
st.markdown("---")
st.caption(
    """
    <div style="text-align: center; color: #6c757d; font-size: 0.9rem;">
        Model: Random Forest Classifier | Trained on Give Me Some Credit Dataset<br>
        Educational demo only — not for actual credit decisions.<br>
        © 2026 NPA Prediction Project | For learning purposes
    </div>
    """,
    unsafe_allow_html=True
)