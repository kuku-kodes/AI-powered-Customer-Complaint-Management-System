import React, { useCallback, useRef, useState } from 'react';
import { Upload } from 'lucide-react';

interface UploadDropzoneProps {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}

export function UploadDropzone({ onFileSelect, disabled = false }: UploadDropzoneProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleClick = useCallback(() => {
    if (!disabled && fileInputRef.current) {
      fileInputRef.current.click();
    }
  }, [disabled]);

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) {
        onFileSelect(file);
        e.target.value = '';
      }
    },
    [onFileSelect]
  );

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!disabled) setIsDragging(true);
  }, [disabled]);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragging(false);
      if (!disabled) {
        const file = e.dataTransfer.files?.[0];
        if (file) {
          onFileSelect(file);
        }
      }
    },
    [disabled, onFileSelect]
  );

  return (
    <div
      className={`upload-dropzone ${isDragging ? 'upload-dropzone--dragging' : ''}`}
      onClick={handleClick}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && handleClick()}
      aria-label="Upload complaint document"
    >
      <div className="upload-dropzone-content">
        <Upload className="upload-icon" size={28} />
        <p className="upload-dropzone-text">Drag & drop complaint document here</p>
        <p className="upload-dropzone-browse">
          or <span>click to browse</span>
        </p>
      </div>
      <input
        ref={fileInputRef}
        type="file"
        className="hidden-file-input"
        accept=".pdf,.docx,.txt,.eml"
        onChange={handleFileChange}
        aria-hidden="true"
      />
    </div>
  );
}