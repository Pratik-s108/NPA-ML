import React from 'react';
import { Link } from 'react-router-dom';

const LandingPage = () => {
  return (
    <div className="landing-container">
      <nav className="landing-nav">
        <span className="brand"><span className="brand-mark">N</span>NPA Insight</span>
        <Link className="nav-link" to="/login">Sign in</Link>
      </nav>
      <main className="landing-hero">
        <section>
          <p className="eyebrow">Credit risk intelligence</p>
          <h1>Make confident lending decisions.</h1>
          <p className="hero-copy">Turn borrower information into a clear, explainable view of default risk in seconds.</p>
          <div className="action-buttons">
            <Link className="primary-link" to="/signup">Create an account</Link>
            <Link className="secondary-link" to="/login">Sign in</Link>
          </div>
        </section>
        <aside className="hero-summary" aria-label="Risk assessment preview">
          <p className="summary-label">Portfolio health</p>
          <p className="summary-value">86.8%</p>
          <p className="summary-caption">Model ROC-AUC</p>
          <div className="summary-divider" />
          <div className="summary-row"><span>Risk assessment</span><strong>Ready</strong></div>
          <div className="summary-row"><span>Key drivers</span><strong>12 signals</strong></div>
        </aside>
      </main>
      <div className="landing-trust">
        <span>Structured inputs</span><span>Consistent scoring</span><span>Explainable signals</span>
      </div>
    </div>
  );
};
export default LandingPage;
