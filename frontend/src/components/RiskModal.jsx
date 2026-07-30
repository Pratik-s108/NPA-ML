import React from 'react';

const RiskModal = ({ data, onClose }) => {
  return (
    <div className="risk-modal-container" onClick={onClose}>
      <div className="risk-modal">
        <h3 className="modal-title">{data.name}</h3>
        <p className="modal-description">{data.explanation}</p>
        <div className="modal-details">
          <p><strong>Purpose:</strong> {data.purpose}</p>
          <p><strong>Impact:</strong> {data.impact}</p>
          <p><strong>Example:</strong> {data.example}</p>
        </div>
        <button
          className="close-button"
          type="button"
          onClick={onClose}
        >
          ×
        </button>
      </div>
    </div>
  );
};
export default RiskModal;