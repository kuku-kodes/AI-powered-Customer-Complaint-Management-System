import React, { useCallback, useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { Sparkles, FileText, Info } from 'lucide-react';
import { RootState } from '../../app/store';
import { sendMessageToCopilot, uploadDocumentToCopilot, addUserMessage } from '../../features/complaint/complaintSlice';
import { Panel } from '../layout/Panel';
import { UploadDropzone } from './UploadDropzone';
import { ExtractionProgress } from './ExtractionProgress';
import { AssistantMessage } from './AssistantMessage';
import { ChatComposer } from './ChatComposer';

export function CopilotPanel() {
  const dispatch = useDispatch();
  const { conversation, extractionStatus, extractionProgress, loading, error } = useSelector(
    (state: RootState) => state.complaint
  );
  const [showPasteInput, setShowPasteInput] = useState(false);
  const [pasteText, setPasteText] = useState('');

  const handleFileSelect = useCallback(
    (file: File) => {
      dispatch(uploadDocumentToCopilot(file) as any);
    },
    [dispatch]
  );

  const handleSendMessage = useCallback(
    (message: string) => {
      dispatch(addUserMessage(message));
      dispatch(sendMessageToCopilot(message) as any);
    },
    [dispatch]
  );

  const handlePasteSubmit = useCallback(() => {
    if (pasteText.trim()) {
      dispatch(addUserMessage(pasteText));
      dispatch(sendMessageToCopilot(pasteText) as any);
      setPasteText('');
      setShowPasteInput(false);
    }
  }, [pasteText, dispatch]);

  return (
    <Panel className="copilot-panel">
      {/* Header */}
      <div className="copilot-header">
        <div className="copilot-title">
          <Sparkles className="sparkle-icon" size={18} />
          AI Complaint Intake Assistant
        </div>
        <span className="beta-badge">BETA</span>
      </div>

      {/* Upload Dropzone */}
      <UploadDropzone onFileSelect={handleFileSelect} disabled={loading} />

      {/* OR Divider */}
      <div className="or-divider">
        <hr className="or-divider-line" />
        <span className="or-divider-text">OR</span>
        <hr className="or-divider-line" />
      </div>

      {/* Paste Text Button / Input */}
      {!showPasteInput ? (
        <button className="btn-paste" onClick={() => setShowPasteInput(true)}>
          <FileText size={16} />
          Paste Complaint Text / Email
        </button>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <textarea
            className="chat-input"
            style={{ minHeight: 100, resize: 'vertical' }}
            value={pasteText}
            onChange={(e) => setPasteText(e.target.value)}
            placeholder="Paste complaint text or email content here..."
            disabled={loading}
            aria-label="Paste complaint text"
          />
          <div style={{ display: 'flex', gap: 8 }}>
            <button
              className="btn btn-primary"
              onClick={handlePasteSubmit}
              disabled={loading || !pasteText.trim()}
              style={{ flex: 1 }}
            >
              Submit Text
            </button>
            <button
              className="btn btn-outline"
              onClick={() => {
                setShowPasteInput(false);
                setPasteText('');
              }}
              disabled={loading}
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Upload Info Box */}
      <div className="upload-info-box">
        <Info className="info-icon" size={16} />
        <span>
          Supported formats: PDF, DOCX, TXT, EML<br />
          Max file size: 10MB
        </span>
      </div>

      {/* Extraction Progress */}
      {(extractionStatus === 'uploading' || extractionStatus === 'extracting') && (
        <ExtractionProgress progress={extractionProgress} status={extractionStatus} />
      )}

      {/* Error Message */}
      {error && (
        <div className="error-message">
          <Info size={14} />
          <span>{error}</span>
        </div>
      )}

      {/* Conversation Messages */}
      {conversation.length > 1 && (
        <div className="conversation-messages">
          {conversation.slice(1).map((msg) => (
            msg.role === 'user' ? (
              <div key={msg.id} className="user-message">
                <div className="user-avatar">U</div>
                <div className="user-message-text">{msg.content}</div>
              </div>
            ) : null
          ))}
        </div>
      )}

      {/* Assistant Message */}
      <AssistantMessage messages={conversation} loading={loading} />

      {/* Chat Composer */}
      <ChatComposer onSend={handleSendMessage} disabled={loading} />
    </Panel>
  );
}