import React from 'react';

const AboutPanel = ({ isOpen, onClose }) => {
  if (!isOpen) return null;
  return (
    <div className="about-panel-overlay" onClick={onClose}>
      <div className="about-panel" onClick={e => e.stopPropagation()}>
        <h3>About NPA Prediction</h3>
        <p>This app predicts National Prediction Assessment outcomes using a machine learning model trained on historical data.</p>
        <button onClick={onClose}>Close</button>
      </div>
    </div>
  );
};
export default AboutPanel;