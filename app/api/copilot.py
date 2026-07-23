import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.copilot import ChatRequest, ChatResponse, UploadResponse
from app.agent.graph import AIVOAAgent
from app.services.document_service import document_service

router = APIRouter(prefix="/copilot", tags=["AI Co-Pilot"])

# In-memory thread state for demo purposes.
_thread_states: dict[str, dict] = {}


def get_agent(db: AsyncSession) -> AIVOAAgent:
    """Create a new agent instance for each request using the current DB session."""
    return AIVOAAgent(db)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_copilot(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """Process a chat message through the AIVOA Co-Pilot agent."""
    agent = get_agent(db)
    prior_state = _thread_states.get(request.thread_id)
    result = await agent.process_message(request.thread_id, request.message, prior_state=prior_state)
    _thread_states[request.thread_id] = result.get("thread_state", {})

    # Build response
    complaint_data = result.get("complaint_state")
    tool_calls = result.get("tool_calls", [])

    # Extract risk assessment from tool calls if available
    risk_assessment = None
    for tc in tool_calls:
        if "risk_assessment" in tc:
            risk_assessment = tc["risk_assessment"]
            break

    # Build risk assessment from complaint data if not found in tool calls
    if risk_assessment is None and complaint_data:
        if complaint_data.get("ai_severity") or complaint_data.get("ai_next_action"):
            risk_assessment = {
                "severity": complaint_data.get("ai_severity"),
                "next_action": complaint_data.get("ai_next_action"),
                "reasoning": complaint_data.get("ai_summary"),
            }

    return ChatResponse(
        thread_id=request.thread_id,
        ai_message=result.get("ai_response", "I've processed your request."),
        complaint=complaint_data,
        risk_assessment=risk_assessment,
        tool_calls=tool_calls,
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    thread_id: str = Form("default"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a document for extraction."""
    # Validate file type
    allowed_types = {"pdf", "docx", "txt", "eml"}
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {ext}. Allowed: {', '.join(allowed_types)}",
        )

    # Read file content
    content = await file.read()

    # Save file
    file_path = await document_service.save_file(content, file.filename)

    # Extract text
    extracted_text = await document_service.extract_text(file_path)

    # Process through agent
    agent = get_agent(db)
    prior_state = _thread_states.get(thread_id)
    result = await agent.process_message(
        thread_id,
        extracted_text,
        msg_type="document",
        prior_state=prior_state,
    )
    _thread_states[thread_id] = result.get("thread_state", {})

    # Extract risk assessment from tool calls for upload response
    upload_tool_calls = result.get("tool_calls", [])
    upload_risk_assessment = None
    for tc in upload_tool_calls:
        if "risk_assessment" in tc:
            upload_risk_assessment = tc["risk_assessment"]
            break

    upload_complaint_data = result.get("complaint_state")
    if upload_risk_assessment is None and upload_complaint_data:
        if upload_complaint_data.get("ai_severity") or upload_complaint_data.get("ai_next_action"):
            upload_risk_assessment = {
                "severity": upload_complaint_data.get("ai_severity"),
                "next_action": upload_complaint_data.get("ai_next_action"),
                "reasoning": upload_complaint_data.get("ai_summary"),
            }

    return UploadResponse(
        file_id=str(uuid.uuid4()),
        filename=file.filename,
        extracted_text=extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
        message=result.get("ai_response", "Document processed successfully."),
        complaint=upload_complaint_data,
        risk_assessment=upload_risk_assessment,
    )
