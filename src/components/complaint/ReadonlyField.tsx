import React from 'react';
import { Calendar } from 'lucide-react';

interface ReadonlyFieldProps {
  label: string;
  value?: string | null;
  placeholder?: string;
  fullWidth?: boolean;
  type?: 'text' | 'textarea' | 'date' | 'select';
  suffix?: string;
  options?: { value: string; label: string }[];
}

export function ReadonlyField({
  label,
  value,
  placeholder = 'Awaiting AI extraction...',
  fullWidth = false,
  type = 'text',
  suffix,
  options,
}: ReadonlyFieldProps) {
  const inputId = label.toLowerCase().replace(/\s+/g, '-');

  const renderInput = () => {
    switch (type) {
      case 'textarea':
        return (
          <textarea
            id={inputId}
            value={value ?? ''}
            placeholder={placeholder}
            readOnly
            aria-label={label}
          />
        );
      case 'date':
        return (
          <div className="field-with-icon">
            <input
              id={inputId}
              type="text"
              value={value ?? ''}
              placeholder={placeholder}
              readOnly
              aria-label={label}
            />
            <Calendar className="field-icon" size={16} />
          </div>
        );
      case 'select':
        return (
          <select
            id={inputId}
            value={value ?? ''}
            disabled
            aria-label={label}
          >
            <option value="">{placeholder}</option>
            {options?.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        );
      default:
        if (suffix) {
          return (
            <div className="field-with-suffix">
              <input
                id={inputId}
                type="text"
                value={value ?? ''}
                placeholder={placeholder}
                readOnly
                aria-label={label}
              />
              <span className="field-suffix">{suffix}</span>
            </div>
          );
        }
        return (
          <input
            id={inputId}
            type="text"
            value={value ?? ''}
            placeholder={placeholder}
            readOnly
            aria-label={label}
          />
        );
    }
  };

  return (
    <div className={`readonly-field ${fullWidth ? 'field--full-width' : ''}`}>
      <label htmlFor={inputId}>{label}</label>
      {renderInput()}
    </div>
  );
}