import React from 'react';
import { Bot } from 'lucide-react';
import { ChatMessage } from '../../features/complaint/complaintTypes';

interface AssistantMessageProps {
  messages: ChatMessage[];
  loading: boolean;
}

export function AssistantMessage({ messages, loading }: AssistantMessageProps) {
  // Show the last assistant message
  const lastAssistantMessage = [...messages]
    .reverse()
    .find((m) => m.role === 'assistant');

  return (
    <div className="assistant-section">
      <span className="assistant-label">AI Assistant</span>
      <div className="assistant-card">
        <div className="assistant-avatar">
          <Bot size={16} />
        </div>
        <div className="assistant-text">
          {lastAssistantMessage ? (
            <p>{lastAssistantMessage.content}</p>
          ) : (
            <p>
              Upload a complaint document or paste text above. I will automatically
              extract the details and populate the form for you.
            </p>
          )}
          {loading && (
            <div className="loading-dots">
              <span />
              <span />
              <span />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}