from typing import TypedDict, Optional, Any, Annotated
import uuid
import operator


class ComplaintState(TypedDict):
    """State representing a complaint being built/edited by the AI agent."""
    complaint_id: Optional[str]
    complaint_source: Optional[str]
    customer_name: Optional[str]
    product_name: Optional[str]
    product_strength_grade: Optional[str]
    batch_lot_number: Optional[str]
    manufacturing_date: Optional[str]
    expiry_date: Optional[str]
    affected_quantity: Optional[str]
    complaint_type: Optional[str]
    complaint_date: Optional[str]
    detailed_description: Optional[str]
    ai_severity: Optional[str]
    ai_next_action: Optional[str]
    ai_summary: Optional[str]
    status: Optional[str]


class AgentState(TypedDict):
    """State for the AIVOA Co-Pilot LangGraph agent."""
    thread_id: str
    messages: Annotated[list[dict], operator.add]
    complaint_state: Optional[ComplaintState]
    current_complaint_id: Optional[str]
    tool_calls: Annotated[list[dict], operator.add]
    ai_response: str
    needs_assessment_update: bool