"""
Streamlit NPA Prediction App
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

# ---------------------------
# Page configuration
# ---------------------------
st.set_page_config(
    page_title="NPA Prediction App",
    page_icon="💳",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("💳 NPA (Loan Default) Prediction")
st.markdown(
    """
    Enter the applicant's details below to get a prediction of whether the loan
    is likely to become a Non-Performing Asset (NPA) within two years.
    """
)

# ---------------------------
# Sidebar: Feature importances
# ---------------------------
st.sidebar.header("🔑 What drives the prediction?")
st.sidebar.markdown(
    """
    The model uses the following features (ordered by importance):
    """
)

# Get feature importances from the model
importances = pd.Series(model.feature_importances_, index=FEATURES)
importances = importances.sort_values(ascending=False)

# Plot feature importances in sidebar
fig, ax = plt.subplots(figsize=(6, 4))
importances.plot(kind="barh", ax=ax, color="#4c72b0")
ax.set_xlabel("Importance")
ax.set_title("Feature Importances (Random Forest)")
plt.tight_layout()
st.sidebar.pyplot(fig)
st.sidebar.caption("Higher bars = more influence on prediction")

# ---------------------------
# Input form
# ---------------------------
st.subheader("📋 Applicant Information")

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
                step=1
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
                format="%.2f" if feature in ["RevolvingUtilizationOfUnsecuredLines", "DebtRatio"] else "%d"
            )

# Convert to DataFrame in the correct column order
input_df = pd.DataFrame([input_data])[FEATURES]

# ---------------------------
# Prediction button
# ---------------------------
if st.button("🔮 Predict NPA Risk", type="primary"):
    # Get probability of class 1 (NPA)
    npa_prob = model.predict_proba(input_df)[0, 1]
    npa_pred = model.predict(input_df)[0]

    # Determine risk level and display
    st.subheader("📊 Prediction Result")
    if npa_prob < 0.3:
        risk_label = "Low Risk"
        risk_color = "green"
        outcome = "Likely to remain a performing loan"
    elif npa_prob < 0.7:
        risk_label = "Medium Risk"
        risk_color = "orange"
        outcome = "Uncertain — monitor closely"
    else:
        risk_label = "High Risk"
        risk_color = "red"
        outcome = "Likely to become NPA"

    # Show result with colored badge
    st.markdown(
        f"""
        <div style="
            padding: 15px;
            border-radius: 10px;
            background-color: {risk_color}20;
            border-left: 5px solid {risk_color};
            ">
            <h3 style="color: {risk_color}; margin: 0;">{risk_label}</h3>
            <p style="font-size: 1.1rem; margin: 5px 0 0 0;">
                {outcome}
            </p>
            <p style="font-size: 1rem; margin: 5px 0 0 0;">
                Probability of NPA: <b>{npa_prob:.2%}</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Optional: show a simple progress bar for risk level
    st.progress(int(npa_prob * 100))

    # Show input summary
    with st.expander("🔍 See input summary"):
        st.dataframe(input_df.T.rename(columns={0: "Value"}))

# ---------------------------
# Footer
# ---------------------------
st.markdown("---")
st.caption(
    """
    Model: Random Forest Classifier trained on the 'Give Me Some Credit' dataset.
    Educational demo only — not for actual credit decisions.
    """
)