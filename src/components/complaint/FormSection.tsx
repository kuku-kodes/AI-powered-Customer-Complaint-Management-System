import React from 'react';

interface FormSectionProps {
  number: string;
  title: string;
  children: React.ReactNode;
}

export function FormSection({ number, title, children }: FormSectionProps) {
  return (
    <div className="form-section">
      <div className="form-section-header">
        <span className="section-number">{number}</span>
        <span className="section-title">{title}</span>
      </div>
      <hr className="section-divider" />
      <div className="form-fields-grid">
        {children}
      </div>
    </div>
  );
}