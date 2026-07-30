import React, { useEffect, useState } from 'react';
import { predictionAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import Button from '../components/Button';
import Chart from '../components/Chart';
import RiskModal from '../components/RiskModal';

const initialForm = {
  age: 35,
  RevolvingUtilizationOfUnsecuredLines: 0.2,
  DebtRatio: 0.3,
  MonthlyIncome: 5000,
  NumberOfTime30_59DaysPastDueNotWorse: 0,
  NumberOfTime60_89DaysPastDueNotWorse: 0,
  NumberOfTimes90DaysLate: 0,
  NumberOfDependents: 0,
  NumberOfOpenCreditLinesAndLoans: 5,
  NumberRealEstateLoansOrLines: 0,
};

const fields = [
  ['age', 'Age', 18, 100, 1],
  ['RevolvingUtilizationOfUnsecuredLines', 'Credit Utilization (0 to 1)', 0, 1, 0.01],
  ['DebtRatio', 'Debt Ratio', 0, undefined, 0.01],
  ['MonthlyIncome', 'Monthly Income', 0, undefined, 1],
  ['NumberOfTime30_59DaysPastDueNotWorse', '30-59 Day Late Payments', 0, undefined, 1],
  ['NumberOfTime60_89DaysPastDueNotWorse', '60-89 Day Late Payments', 0, undefined, 1],
  ['NumberOfTimes90DaysLate', '90+ Day Late Payments', 0, undefined, 1],
  ['NumberOfDependents', 'Dependents', 0, undefined, 1],
  ['NumberOfOpenCreditLinesAndLoans', 'Open Credit Lines and Loans', 0, undefined, 1],
  ['NumberRealEstateLoansOrLines', 'Real Estate Loans or Lines', 0, undefined, 1],
];

const riskExplanations = {
  RevolvingUtilizationOfUnsecuredLines: {
    name: 'Credit Utilization',
    explanation: 'The percentage of available credit being used.',
    purpose: 'Indicates how much of your credit limit is utilized, which affects credit scores.',
    impact: 'Higher utilization can lower your credit score.',
    example: 'If your credit limit is $10,000 and you have $2,000 used, utilization is 0.2 (20%).',
  },
  DebtRatio: {
    name: 'Debt Ratio',
    explanation: 'The ratio of total debt to total assets.',
    purpose: 'Measures financial leverage; higher ratios indicate more debt.',
    impact: 'A higher debt ratio can increase risk of default.',
    example: 'If total debt is $50,000 and assets are $100,000, debt ratio is 0.5 (50%).',
  },
  MonthlyIncome: {
    name: 'Monthly Income',
    explanation: 'The borrower\'s monthly gross income.',
    purpose: 'Higher income suggests better capacity to repay debts.',
    impact: 'Lower income increases default risk.',
    example: '$5,000 monthly income provides more stability than $2,000.',
  },
  NumberOfTime30_59DaysPastDueNotWorse: {
    name: '30-59 Day Late Payments',
    explanation: 'Number of accounts 30-59 days past due.',
    purpose: 'Indicates past payment delays.',
    impact: 'More late payments increase default risk.',
    example: '2 instances in the last year shows moderate risk.',
  },
  NumberOfTime60_89DaysPastDueNotWorse: {
    name: '60-89 Day Late Payments',
    explanation: 'Number of accounts 60-89 days past due.',
    purpose: 'Indicates more delayed payments.',
    impact: 'More late payments increase default risk.',
    example: '1 instance in the last year shows some risk.',
  },
  NumberOfTimes90DaysLate: {
    name: '90+ Day Late Payments',
    explanation: 'Number of accounts 90+ days past due.',
    purpose: 'Shows severe past payment issues.',
    impact: 'Severe delays significantly increase risk.',
    example: '3 instances in the last year shows high risk.',
  },
  NumberOfDependents: {
    name: 'Dependents',
    explanation: 'Number of dependents the borrower has.',
    purpose: 'Burden of responsibility can affect repayment capacity.',
    impact: 'More dependents may increase default risk.',
    example: '3 dependents versus 0 can change risk profile significantly.',
  },
  NumberOfOpenCreditLinesAndLoans: {
    name: 'Open Credit Lines and Loans',
    explanation: 'Total number of open credit accounts.',
    purpose: 'More open accounts can indicate higher financial exposure.',
    impact: 'More open accounts may increase default risk.',
    example: '8 open accounts versus 2 can show higher risk.',
  },
  NumberRealEstateLoansOrLines: {
    name: 'Real Estate Loans or Lines',
    explanation: 'Number of active real estate loans or lines of credit.',
    purpose: 'Real estate debt impacts overall financial stability.',
    impact: 'More real estate loans can affect debt ratio.',
    example: '1 real estate loan versus 0 can change overall risk.',
  },
  age: {
    name: 'Age',
    explanation: 'Borrower\'s age in years.',
    purpose: 'Age can influence financial stability and repayment capacity.',
    impact: 'Younger or older ages may affect risk profile.',
    example: 'Age 25 versus 65 can show different risk characteristics.',
  },
};

const DashboardPage = () => {
  const [prediction, setPrediction] = useState(null);
  const [modelMetrics, setModelMetrics] = useState(null);
  const [featureImportance, setFeatureImportance] = useState(null);
  const [formData, setFormData] = useState(initialForm);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [modalData, setModalData] = useState(null);
  const { logout } = useAuth();

  useEffect(() => {
    Promise.all([predictionAPI.getModelMetrics(), predictionAPI.getFeatureImportance()])
      .then(([metrics, importance]) => {
        setModelMetrics(metrics);
        setFeatureImportance(importance);
      })
      .catch((err) => setError(err.message));
  }, []);

  const handleChange = ({ target: { name, value } }) => {
    setFormData((current) => ({ ...current, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const input = Object.fromEntries(
        Object.entries(formData).map(([key, value]) => [key, value === '' && key === 'MonthlyIncome' ? null : Number(value)])
      );
      setPrediction(await predictionAPI.predict(input));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleShowModal = (fieldName) => {
    const data = riskExplanations[fieldName];
    if (data) {
      setModalOpen(true);
      setModalData(data);
    }
  };

  const handleCloseModal = () => {
    setModalOpen(false);
    setModalData(null);
  };

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape' && modalOpen) {
        handleCloseModal();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [modalOpen]);

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">Decision workspace</p>
          <h1 className="dashboard-title">Credit risk assessment</h1>
          <p className="dashboard-subtitle">Estimate the likelihood of default from a borrower profile.</p>
        </div>
        <Button variant="secondary" onClick={() => { logout(); window.location.href = '/login'; }}>Logout</Button>
      </header>

      <section className="workspace-grid">
        <form onSubmit={handleSubmit} className="prediction-card assessment-panel">
          <div className="panel-heading">
            <div><p className="eyebrow">New assessment</p><h2>Borrower profile</h2></div>
            <span className="step-badge">10 inputs</span>
          </div>
          <div className="feature-grid">
            {fields.map(([name, label, min, max, step]) => (
              <div className="form-group" key={name}>
                <div className="form-label-container">
                  <label className="form-label" htmlFor={name}>{label}</label>
                  <button
                    className="question-mark-button"
                    onClick={() => handleShowModal(name)}
                    aria-label={`Explain ${label}`}
                  >
                    ❓
                  </button>
                </div>
                <input className="form-input" id={name} name={name} type="number" min={min} max={max} step={step} value={formData[name]} onChange={handleChange} required={name !== 'MonthlyIncome'} />
              </div>
            ))}
          </div>
          <Button type="submit" disabled={loading}>{loading ? 'Assessing...' : 'Assess risk'}</Button>
        </form>

        <aside className="prediction-card insight-panel">
          <p className="eyebrow">Latest result</p>
          {prediction ? (
            <div className={`prediction-value risk-${prediction.risk_level.toLowerCase()}`}>
              <span className="risk-dot" />
              <p className="risk-label">{prediction.risk_level} risk</p>
              <p className="risk-score">{(prediction.probability * 100).toFixed(1)}<small>%</small></p>
              <p className="risk-description">Estimated probability of default</p>
            </div>
          ) : <div className="empty-result"><span className="empty-icon">%</span><h3>Ready when you are</h3><p>Complete the borrower profile to generate a risk assessment.</p></div>}
          {error && <div className="error-message">{error}</div>}
        </aside>
      </section>

      {modelMetrics && (
        <section className="metrics-section">
          <div className="section-heading"><div><p className="eyebrow">Model quality</p><h2>Performance snapshot</h2></div><span>Random Forest</span></div>
          <div className="metrics-grid">
            {Object.entries(modelMetrics).filter(([, value]) => typeof value !== 'object').map(([key, value]) => (
              <div key={key} className="metric-card"><p>{key.replaceAll('_', ' ')}</p><strong>{typeof value === 'number' ? value.toFixed(4) : value}</strong></div>
            ))}
          </div>
        </section>
      )}

      {featureImportance && (
        <section className="importance-section">
          <div className="section-heading"><div><p className="eyebrow">Model interpretation</p><h2>Feature importance</h2></div></div>
          <div className="importance-container"><Chart data={featureImportance.map(({ feature, importance }) => ({ label: feature, value: importance }))} width={600} height={400} /></div>
        </section>
      )}

      {modalOpen && <RiskModal data={modalData} onClose={handleCloseModal} />}
    </div>
  );
};

export default DashboardPage;