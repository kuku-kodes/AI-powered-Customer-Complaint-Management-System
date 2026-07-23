from pydantic import BaseModel
from typing import Optional, Any
from app.schemas.complaint import ComplaintResponse


class ChatRequest(BaseModel):
    thread_id: str
    message: str


class ChatResponse(BaseModel):
    thread_id: str
    ai_message: str
    complaint: Optional[ComplaintResponse] = None
    risk_assessment: Optional[dict] = None
    tool_calls: list[dict] = []


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    extracted_text: str
    message: str
    complaint: Optional[ComplaintResponse] = None
    risk_assessment: Optional[dict] = None