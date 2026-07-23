import React from 'react';

interface ExtractionProgressProps {
  progress: number;
  status: string;
}

export function ExtractionProgress({ progress, status }: ExtractionProgressProps) {
  return (
    <div className="extraction-progress">
      <span className="progress-label">Extraction Progress</span>
      <div className="progress-bar-container">
        <div className="progress-bar">
          <div
            className="progress-bar-fill"
            style={{ width: `${Math.min(progress, 100)}%` }}
          />
        </div>
        <span className="progress-percentage">{Math.round(progress)}%</span>
      </div>
      <p className="progress-status">Analyzing document content and extracting key details...</p>
      <p className="progress-subtext">Please wait, this may take a few moments.</p>
    </div>
  );
}