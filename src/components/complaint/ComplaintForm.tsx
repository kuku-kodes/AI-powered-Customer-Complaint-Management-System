import React, { useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { RotateCcw, Save } from 'lucide-react';
import { RootState } from '../../app/store';
import { resetComplaintView } from '../../features/complaint/complaintSlice';
import { Panel } from '../layout/Panel';
import { FormSection } from './FormSection';
import { ReadonlyField } from './ReadonlyField';
import { RiskFields } from './RiskFields';

const complaintSourceOptions = [
  { value: 'pharmacy', label: 'Pharmacy' },
  { value: 'distributor', label: 'Distributor' },
  { value: 'internal', label: 'Internal' },
  { value: 'customer', label: 'Customer' },
  { value: 'other', label: 'Other' },
];

export function ComplaintForm() {
  const dispatch = useDispatch();
  const { currentComplaint, riskAssessment, loading } = useSelector(
    (state: RootState) => state.complaint
  );

  const handleReset = useCallback(() => {
    if (window.confirm('Are you sure you want to reset the form? All extracted data will be cleared.')) {
      dispatch(resetComplaintView());
    }
  }, [dispatch]);

  const handleSave = useCallback(() => {
    // For AI-only workflow, saving is handled by the backend automatically
    // This button could trigger a "mark ready for triage" action in the future
    alert('Complaint data is automatically persisted by the AI Co-Pilot.');
  }, []);

  return (
    <Panel>
      <div className="complaint-form" style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        {/* Header */}
        <div className="form-header">
          <div className="form-title-group">
            <h2>Log Customer Complaint</h2>
            <p className="form-subtitle">API & FDQ Quality Assurance Module</p>
          </div>
          <span className="status-badge">
            {currentComplaint?.status ? currentComplaint.status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()) : 'Pending Triage'}
          </span>
        </div>
        <hr className="form-divider" />

        {/* Form Sections */}
        <div style={{ flex: 1, overflow: 'auto' }}>
          {/* Section 1: Origin & Customer Details */}
          <FormSection number="1" title="Origin & Customer Details">
            <ReadonlyField
              label="Complaint Source"
              value={currentComplaint?.complaint_source}
              type="select"
              options={complaintSourceOptions}
            />
            <ReadonlyField
              label="Customer Name"
              value={currentComplaint?.customer_name}
            />
          </FormSection>

          {/* Section 2: Product & Batch Identification */}
          <FormSection number="2" title="Product & Batch Identification">
            <ReadonlyField
              label="Product Name"
              value={currentComplaint?.product_name}
            />
            <ReadonlyField
              label="Product Strength/Grade"
              value={currentComplaint?.product_strength_grade}
            />
            <ReadonlyField
              label="Batch/Lot Number"
              value={currentComplaint?.batch_lot_number}
            />
            <ReadonlyField
              label="Manufacturing Date"
              value={currentComplaint?.manufacturing_date}
              type="date"
            />
            <ReadonlyField
              label="Expiry Date"
              value={currentComplaint?.expiry_date}
              type="date"
            />
            <ReadonlyField
              label="Quantity Affected"
              value={currentComplaint?.affected_quantity}
              suffix="kg"
            />
          </FormSection>

          {/* Section 3: Complaint Details */}
          <FormSection number="3" title="Complaint Details">
            <ReadonlyField
              label="Complaint Type"
              value={currentComplaint?.complaint_type}
            />
            <ReadonlyField
              label="Complaint Date"
              value={currentComplaint?.complaint_date}
              type="date"
            />
            <ReadonlyField
              label="Detailed Complaint Description"
              value={currentComplaint?.detailed_description}
              type="textarea"
              fullWidth
            />
          </FormSection>

          {/* Section 4: Initial Assessment & Priority */}
          <FormSection number="4" title="Initial Assessment & Priority">
            <RiskFields assessment={riskAssessment} />
          </FormSection>
        </div>

        {/* Bottom Actions */}
        <div className="form-actions">
          <button className="btn btn-outline" onClick={handleReset} disabled={loading}>
            <RotateCcw size={14} />
            Reset Form
          </button>
          <button className="btn btn-primary" onClick={handleSave} disabled={loading}>
            <Save size={14} />
            Save Complaint
          </button>
        </div>
      </div>
    </Panel>
  );
}