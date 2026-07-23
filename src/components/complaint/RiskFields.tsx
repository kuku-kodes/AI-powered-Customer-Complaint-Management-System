import React from 'react';
import { AlertTriangle } from 'lucide-react';
import { RiskAssessment } from '../../features/complaint/complaintTypes';

interface RiskFieldsProps {
  assessment: RiskAssessment | null;
}

export function RiskFields({ assessment }: RiskFieldsProps) {
  if (!assessment) {
    return (
      <div className="risk-assessment-section">
        <div className="readonly-field">
          <label>Initial Severity</label>
          <input
            type="text"
            value=""
            placeholder="Awaiting AI extraction..."
            readOnly
            aria-label="Initial severity"
          />
        </div>
      </div>
    );
  }

  const severityClass = assessment.severity?.toLowerCase() === 'critical'
    ? 'risk-badge--critical'
    : assessment.severity?.toLowerCase() === 'major'
    ? 'risk-badge--major'
    : 'risk-badge--minor';

  return (
    <div className="risk-assessment-section">
      <div className="risk-fields-grid">
        <div className="readonly-field">
          <label>Initial Severity</label>
          <div>
            <span className={`risk-badge ${severityClass}`}>
              <AlertTriangle size={12} style={{ marginRight: 4 }} />
              {assessment.severity || 'Unknown'}
            </span>
          </div>
        </div>
        <div className="readonly-field">
          <label>Priority / Next Action</label>
          <input
            type="text"
            value={assessment.next_action ?? ''}
            placeholder="Awaiting AI extraction..."
            readOnly
            aria-label="Priority"
          />
        </div>
      </div>
      {assessment.reasoning && (
        <div className="readonly-field field--full-width" style={{ marginTop: 8 }}>
          <label>AI Assessment Reasoning</label>
          <textarea
            value={assessment.reasoning}
            readOnly
            aria-label="Assessment reasoning"
            style={{ minHeight: 60 }}
          />
        </div>
      )}
    </div>
  );
}