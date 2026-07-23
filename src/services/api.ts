import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ChatRequest {
  thread_id: string;
  message: string;
}

export interface ChatResponse {
  thread_id: string;
  ai_message: string;
  complaint: Record<string, unknown> | null;
  risk_assessment: Record<string, unknown> | null;
  tool_calls: Record<string, unknown>[];
}

export interface UploadResponse {
  file_id: string;
  filename: string;
  extracted_text: string;
  message: string;
  complaint?: Record<string, unknown>;
  risk_assessment?: Record<string, unknown>;
}

export const copilotApi = {
  sendMessage: async (threadId: string, message: string): Promise<ChatResponse> => {
    const response = await api.post<ChatResponse>('/copilot/chat', {
      thread_id: threadId,
      message,
    });
    return response.data;
  },

  uploadDocument: async (threadId: string, file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('thread_id', threadId);
    const response = await api.post<UploadResponse>('/copilot/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getComplaint: async (complaintId: string): Promise<Record<string, unknown>> => {
    const response = await api.get(`/complaints/${complaintId}`);
    return response.data;
  },
};

export default api;