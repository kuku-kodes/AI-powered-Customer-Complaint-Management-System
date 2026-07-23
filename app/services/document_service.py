import os
import uuid
from pathlib import Path
from typing import Optional

from app.config import settings


class DocumentService:
    async def save_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file and return the file path."""
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(exist_ok=True)

        file_id = str(uuid.uuid4())
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"
        safe_filename = f"{file_id}.{ext}"
        file_path = upload_dir / safe_filename

        with open(file_path, "wb") as f:
            f.write(file_content)

        return str(file_path)

    async def extract_text(self, file_path: str) -> str:
        """Extract text from uploaded document based on file type."""
        ext = file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""
        
        if ext == "pdf":
            return await self._extract_pdf(file_path)
        elif ext == "docx":
            return await self._extract_docx(file_path)
        elif ext == "txt":
            return await self._extract_txt(file_path)
        elif ext == "eml":
            return await self._extract_eml(file_path)
        else:
            return await self._extract_txt(file_path)

    async def _extract_pdf(self, file_path: str) -> str:
        """Extract text from PDF using PyMuPDF."""
        try:
            import fitz
            text_parts = []
            doc = fitz.open(file_path)
            for page in doc:
                text_parts.append(page.get_text())
            doc.close()
            return "\n".join(text_parts)
        except ImportError:
            return f"[PDF file saved at {file_path}. Install PyMuPDF for text extraction.]"
        except Exception as e:
            return f"[Error extracting PDF: {str(e)}]"

    async def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX using python-docx."""
        try:
            from docx import Document
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs])
        except ImportError:
            return f"[DOCX file saved at {file_path}. Install python-docx for text extraction.]"
        except Exception as e:
            return f"[Error extracting DOCX: {str(e)}]"

    async def _extract_txt(self, file_path: str) -> str:
        """Extract text from plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except Exception as e:
            return f"[Error reading text file: {str(e)}]"

    async def _extract_eml(self, file_path: str) -> str:
        """Extract text from EML file (simple text extraction)."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            # Simple parsing: just return the text content
            return content
        except Exception as e:
            return f"[Error extracting EML: {str(e)}]"


document_service = DocumentService()