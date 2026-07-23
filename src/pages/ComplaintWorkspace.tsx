import React from 'react';
import { ComplaintForm } from '../components/complaint/ComplaintForm';
import { CopilotPanel } from '../components/copilot/CopilotPanel';
import '../styles/complaint-workspace.css';

export function ComplaintWorkspace() {
  return (
    <main className="workspace-page">
      <div className="workspace-grid">
        <ComplaintForm />
        <CopilotPanel />
      </div>
    </main>
  );
}