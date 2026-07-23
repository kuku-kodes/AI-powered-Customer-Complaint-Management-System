export interface Complaint {
  id?: string;
  status?: string;
  complaint_source?: string;
  customer_name?: string;
  product_name?: string;
  product_strength_grade?: string;
  batch_lot_number?: string;
  manufacturing_date?: string;
  expiry_date?: string;
  affected_quantity?: string;
  complaint_type?: string;
  complaint_date?: string;
  detailed_description?: string;
  ai_severity?: string;
  ai_next_action?: string;
  ai_summary?: string;
  created_at?: string;
  updated_at?: string;
}

export interface RiskAssessment {
  severity?: string;
  next_action?: string;
  reasoning?: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
}

export interface ComplaintState {
  currentComplaint: Complaint | null;
  riskAssessment: RiskAssessment | null;
  conversation: ChatMessage[];
  extractionStatus: 'idle' | 'uploading' | 'extracting' | 'complete' | 'error';
  extractionProgress: number;
  loading: boolean;
  error: string | null;
  threadId: string;
}