import React from 'react';
import '../styles/pages.css';

const Footer = () => (
  <footer className="app-footer">
    <span className="footer-brand"><span className="brand-mark">N</span>NPA Insight</span>
    <p>Educational credit-risk assessment workspace. Predictions support review; they are not lending decisions.</p>
    <span>© {new Date().getFullYear()} NPA Insight</span>
  </footer>
);

export default Footer;
