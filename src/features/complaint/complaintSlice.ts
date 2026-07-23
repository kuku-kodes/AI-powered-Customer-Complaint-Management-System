import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { ComplaintState, Complaint, RiskAssessment, ChatMessage } from './complaintTypes';
import { copilotApi } from '../../services/api';

// Simple unique ID generator
const generateId = () => `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

// Generate a unique thread ID for this session
const generateThreadId = () => {
  const stored = localStorage.getItem('aivoa_thread_id');
  if (stored) return stored;
  const newId = `thread_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  localStorage.setItem('aivoa_thread_id', newId);
  return newId;
};

const initialState: ComplaintState = {
  currentComplaint: null,
  riskAssessment: null,
  conversation: [
    {
      id: 'welcome',
      role: 'assistant',
      content: 'Upload a complaint document or paste text above. I will automatically extract the details and populate the form for you.',
      timestamp: new Date().toISOString(),
    },
  ],
  extractionStatus: 'idle',
  extractionProgress: 0,
  loading: false,
  error: null,
  threadId: generateThreadId(),
};

export const sendMessageToCopilot = createAsyncThunk(
  'complaint/sendMessage',
  async (message: string, { getState, rejectWithValue }) => {
    try {
      const state = getState() as { complaint: ComplaintState };
      const response = await copilotApi.sendMessage(state.complaint.threadId, message);
      return response;
    } catch (error: unknown) {
      if (error instanceof Error) {
        return rejectWithValue(error.message);
      }
      return rejectWithValue('Failed to send message');
    }
  }
);

export const uploadDocumentToCopilot = createAsyncThunk(
  'complaint/uploadDocument',
  async (file: File, { getState, rejectWithValue }) => {
    try {
      const state = getState() as { complaint: ComplaintState };
      const response = await copilotApi.uploadDocument(state.complaint.threadId, file);
      return response;
    } catch (error: unknown) {
      if (error instanceof Error) {
        return rejectWithValue(error.message);
      }
      return rejectWithValue('Failed to upload document');
    }
  }
);

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    addUserMessage: (state, action: PayloadAction<string>) => {
      state.conversation.push({
        id: generateId(),
        role: 'user',
        content: action.payload,
        timestamp: new Date().toISOString(),
      });
    },
    resetComplaintView: (state) => {
      state.currentComplaint = null;
      state.riskAssessment = null;
      state.extractionStatus = 'idle';
      state.extractionProgress = 0;
      state.error = null;
      state.conversation = [
        {
          id: 'welcome',
          role: 'assistant',
          content: 'Upload a complaint document or paste text above. I will automatically extract the details and populate the form for you.',
          timestamp: new Date().toISOString(),
        },
      ];
    },
    setExtractionProgress: (state, action: PayloadAction<number>) => {
      state.extractionProgress = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Send Message
    builder
      .addCase(sendMessageToCopilot.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(sendMessageToCopilot.fulfilled, (state, action) => {
        state.loading = false;
        const { ai_message, complaint, risk_assessment } = action.payload;
        
        if (ai_message) {
          state.conversation.push({
            id: generateId(),
            role: 'assistant',
            content: ai_message,
            timestamp: new Date().toISOString(),
          });
        }
        
        if (complaint) {
          state.currentComplaint = complaint as unknown as Complaint;
        }
        
        if (risk_assessment) {
          state.riskAssessment = risk_assessment as unknown as RiskAssessment;
        }
      })
      .addCase(sendMessageToCopilot.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string || 'Failed to send message';
        state.conversation.push({
          id: generateId(),
          role: 'assistant',
          content: 'I encountered an error processing your request. Please try again.',
          timestamp: new Date().toISOString(),
        });
      });

    // Upload Document
    builder
      .addCase(uploadDocumentToCopilot.pending, (state) => {
        state.loading = true;
        state.extractionStatus = 'uploading';
        state.extractionProgress = 30;
        state.error = null;
      })
      .addCase(uploadDocumentToCopilot.fulfilled, (state, action) => {
        state.loading = false;
        state.extractionStatus = 'extracting';
        state.extractionProgress = 70;
        
        const { message, complaint, risk_assessment, filename } = action.payload;
        
        state.conversation.push({
          id: generateId(),
          role: 'user',
          content: `[Uploaded document: ${filename}]`,
          timestamp: new Date().toISOString(),
        });
        
        if (message) {
          state.conversation.push({
            id: generateId(),
            role: 'assistant',
            content: message,
            timestamp: new Date().toISOString(),
          });
        }

        if (complaint) {
          state.currentComplaint = complaint as unknown as Complaint;
        }

        if (risk_assessment) {
          state.riskAssessment = risk_assessment as unknown as RiskAssessment;
        }
        
        state.extractionStatus = 'complete';
        state.extractionProgress = 100;
      })
      .addCase(uploadDocumentToCopilot.rejected, (state, action) => {
        state.loading = false;
        state.extractionStatus = 'error';
        state.error = action.payload as string || 'Failed to upload document';
        state.conversation.push({
          id: generateId(),
          role: 'assistant',
          content: 'I encountered an error uploading the document. Please try again.',
          timestamp: new Date().toISOString(),
        });
      });
  },
});

export const { addUserMessage, resetComplaintView, setExtractionProgress, clearError } = complaintSlice.actions;
export default complaintSlice.reducer;