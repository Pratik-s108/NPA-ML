import React from 'react';
import '../styles/pages.css';

const AboutPage = () => (
  <div className="about-page">
    <section className="about-hero">
      <p className="eyebrow">About NPA</p>
      <h1>Understanding non-performing assets</h1>
      <p>An NPA is a loan or credit facility where repayments have stopped for a sustained period. It signals that a borrower may not meet the terms of the loan and that a lender faces increased credit risk.</p>
    </section>
    <section className="about-grid">
      <article><span className="about-number">01</span><h2>Why it matters</h2><p>NPAs can reduce a lender's interest income, require higher loss provisions, and limit funds available for new lending.</p></article>
      <article><span className="about-number">02</span><h2>How this app helps</h2><p>The dashboard turns borrower credit behaviour, income, debt, and delinquency details into a consistent estimated default-risk score.</p></article>
      <article><span className="about-number">03</span><h2>Use responsibly</h2><p>This project is educational. A score should support human review alongside affordability, policy, and fairness checks—not replace them.</p></article>
    </section>
  </div>
);

export default AboutPage;
