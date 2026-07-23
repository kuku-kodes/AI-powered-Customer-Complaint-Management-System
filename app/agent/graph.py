import json
import uuid
from typing import Any
from datetime import date, datetime

from langgraph.graph import StateGraph, END
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.state import AgentState, ComplaintState
from app.agent.tools import LogComplaintTool, EditComplaintTool, DocumentExtractionTool
from app.config import settings


class AIVOAAgent:
    """AIVOA Co-Pilot LangGraph Agent with complaint management tools."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.log_tool = LogComplaintTool(db)
        self.edit_tool = EditComplaintTool(db)
        self.extract_tool = DocumentExtractionTool(db)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        workflow = StateGraph(AgentState)

        # Define nodes
        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("log_complaint", self._log_complaint)
        workflow.add_node("edit_complaint", self._edit_complaint)
        workflow.add_node("document_extraction", self._document_extraction)
        workflow.add_node("generate_response", self._generate_response)

        # Set entry point
        workflow.set_entry_point("classify_intent")

        # Add conditional edges
        workflow.add_conditional_edges(
            "classify_intent",
            self._route_from_intent,
            {
                "log_complaint": "log_complaint",
                "edit_complaint": "edit_complaint",
                "document_extraction": "document_extraction",
                "generate_response": "generate_response",
            },
        )

        # After each tool, go to generate_response
        workflow.add_edge("log_complaint", "generate_response")
        workflow.add_edge("edit_complaint", "generate_response")
        workflow.add_edge("document_extraction", "generate_response")

        # End
        workflow.add_edge("generate_response", END)

        return workflow.compile()

    async def _classify_intent(self, state: AgentState) -> dict:
        """Classify the user's intent based on the latest message."""
        messages = state.get("messages", [])
        if not messages:
            return {"ai_response": "No message provided.", "tool_calls": []}

        latest_message = messages[-1].get("content", "").lower()
        intent = "generate_response"

        # Detect document extraction intent
        if messages[-1].get("type") == "document":
            intent = "document_extraction"
        # Detect edit intent (corrections)
        elif any(word in latest_message for word in ["sorry", "correction", "update", "change", "edit", "actually", "correct"]):
            intent = "edit_complaint"
        # Detect log intent (new complaint description)
        elif any(word in latest_message for word in ["reported", "complaint", "issue", "problem", "defect", "pharmacy", "batch", "product"]):
            if state.get("current_complaint_id") is None:
                intent = "log_complaint"
            else:
                intent = "edit_complaint"
        # Check for document upload
        elif messages[-1].get("type") == "document":
            intent = "document_extraction"

        return {"tool_calls": [{"intent": intent}], "needs_assessment_update": True}

    def _route_from_intent(self, state: AgentState) -> str:
        """Route to the appropriate tool based on intent."""
        tool_calls = state.get("tool_calls", [])
        if tool_calls:
            last_call = tool_calls[-1]
            intent = last_call.get("intent", "generate_response")
            return intent
        return "generate_response"

    async def _log_complaint(self, state: AgentState) -> dict:
        """Execute Log Complaint tool."""
        messages = state.get("messages", [])
        latest_message = messages[-1].get("content", "") if messages else ""

        # Simple extraction from message text
        extracted = await self._extract_from_text(latest_message)
        
        result = await self.log_tool.run(extracted)
        
        return {
            "complaint_state": result.get("complaint"),
            "current_complaint_id": result.get("complaint_id"),
            "tool_calls": [result],
            "needs_assessment_update": False,
        }

    async def _edit_complaint(self, state: AgentState) -> dict:
        """Execute Edit Complaint tool."""
        complaint_id = state.get("current_complaint_id")
        if not complaint_id:
            return {
                "ai_response": "No active complaint to edit. Please provide a complaint description first.",
                "tool_calls": [],
            }

        messages = state.get("messages", [])
        latest_message = messages[-1].get("content", "") if messages else ""

        # Extract updated fields from message
        updated_fields = await self._extract_edits(latest_message)
        
        if not updated_fields:
            return {
                "ai_response": "I couldn't identify the fields to update. Please specify clearly.",
                "tool_calls": [],
            }

        result = await self.edit_tool.run(complaint_id, updated_fields)
        
        if "error" in result:
            return {"ai_response": result["error"], "tool_calls": [result]}

        return {
            "complaint_state": result.get("complaint"),
            "tool_calls": [result],
            "needs_assessment_update": False,
        }

    async def _document_extraction(self, state: AgentState) -> dict:
        """Execute Document Extraction tool."""
        messages = state.get("messages", [])
        latest_message = messages[-1].get("content", "") if messages else ""

        result = await self.extract_tool.run(latest_message)

        if "error" in result:
            return {
                "ai_response": f"I couldn't extract structured data from the document. {result['error']}",
                "tool_calls": [result],
            }

        return {
            "complaint_state": result.get("complaint"),
            "current_complaint_id": result.get("complaint_id"),
            "tool_calls": [result],
            "needs_assessment_update": False,
        }

    async def _generate_response(self, state: AgentState) -> dict:
        """Generate a human-readable response based on tool results."""
        tool_calls = state.get("tool_calls", [])
        complaint_state = state.get("complaint_state")
        current_message = state.get("messages", [{}])[-1].get("content", "") if state.get("messages") else ""

        # If no tool was called, generate a generic response
        if not tool_calls:
            return {
                "ai_response": "I'm ready to help with your complaint. Please describe the issue or upload a document.",
            }

        last_tool = tool_calls[-1]
        tool_name = last_tool.get("tool", "")

        if tool_name == "log_complaint":
            severity = complaint_state.get("ai_severity", "Unknown") if complaint_state else "Unknown"
            product = complaint_state.get("product_name", "the product") if complaint_state else "the product"
            response = (
                f"I've logged a new complaint for **{product}**. "
                f"**Risk Assessment**: {severity} severity. "
                f"The form has been updated with the extracted details. "
                f"You can provide any corrections if needed."
            )
        elif tool_name == "edit_complaint":
            response = "I've updated the complaint with the corrected information. The form has been refreshed."
        elif tool_name == "document_extraction":
            response = (
                "I've extracted the information from the document and populated the complaint form. "
                "Please review and let me know if any corrections are needed."
            )
        else:
            response = (
                "I've processed your request. The complaint form has been updated accordingly. "
                "Is there anything else you'd like to adjust?"
            )

        return {"ai_response": response}

    async def _extract_from_text(self, text: str) -> dict:
        """Extract complaint fields from natural language text."""
        import re
        extracted = {
            "detailed_description": text,
        }
        
        text_lower = text.lower()

        # Extract product name - look for the actual drug name before dose form
        # E.g., "Amoxicillin capsules" -> "Amoxicillin"
        # Handle "discolored capsules in Amoxicillin capsules" -> take "Amoxicillin"
        dosage_forms = ["capsules", "tablets", "injection", "syrup", "cream", "ointment", "suspension"]
        
        # Find all occurrences of dosage form words and pick the one that has a real drug name before it
        best_product = None
        for form in dosage_forms:
            # Find ALL matches of WORD + form (not just first)
            for match in re.finditer(r'([A-Z][A-Za-z]+)\s+' + form, text):
                candidate = match.group(1)
                # Skip words that are clearly not product names
                if candidate.lower() not in ("in", "of", "for", "the", "a", "an", "and", "or", "with", "discolored", "broken", "damaged", "reported", "please"):
                    best_product = candidate
                    break
            if best_product:
                break
        
        if best_product:
            extracted["product_name"] = best_product
        else:
            # Try "in" or "of" pattern as fallback
            for keyword in ["in ", "of "]:
                for match in re.finditer(r'(?:' + keyword + r')([A-Z][A-Za-z]+)', text):
                    candidate = match.group(1)
                    if candidate.lower() not in ("in", "of", "for", "the", "a", "an", "and", "or", "with", "discolored", "broken"):
                        extracted["product_name"] = candidate
                        break
                if "product_name" in extracted:
                    break

        # Extract strength/grade
        strength_match = re.search(r'(\d+\s*(?:mg|mcg|g|ml|%|iu))', text_lower)
        if strength_match:
            extracted["product_strength_grade"] = strength_match.group(1).strip()

        # Extract batch/lot number
        batch_match = re.search(r'(?:batch|lot)\s*(?:number|no|#)?\s*[:.]?\s*([A-Za-z0-9\-]{3,})', text_lower)
        if batch_match:
            extracted["batch_lot_number"] = batch_match.group(1).strip()

        # Extract complaint source and customer name
        if "pharmacy" in text_lower:
            extracted["complaint_source"] = "pharmacy"

            pharmacy_match = re.search(
                r'\b([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3}\s+Pharmacy)\b',
                text
            )
            if pharmacy_match:
                extracted["customer_name"] = pharmacy_match.group(1).strip()

        elif "distributor" in text_lower:
            extracted["complaint_source"] = "distributor"

            distributor_match = re.search(
                r'\b([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3}\s+Distributors?)\b',
                text
            )
            if distributor_match:
                extracted["customer_name"] = distributor_match.group(1).strip()

        elif "customer" in text_lower or "patient" in text_lower:
            extracted["complaint_source"] = "customer"

        # Extract customer contact name
        # Pattern: "Customer contact is Dr. Riya Shah" or "Contact: Dr. Riya Shah"
        contact_match = re.search(
            r'(?:customer\s+contact|contact\s+(?:person|name|is)|contact:?)\s+(?:is\s+)?'
            r'((?:Dr|Mr|Mrs|Ms)\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
            text, re.IGNORECASE
        )
        if contact_match:
            extracted["customer_name"] = contact_match.group(1).strip()

        # If no contact found, try "XX reported" pattern
        if "customer_name" not in extracted:
            reported_match = re.search(
                r'([A-Za-z]+(?:[-\s][A-Za-z]+)?),\s+.*?\s+reported',
                text
            )
            if reported_match:
                name = reported_match.group(1).strip()
                if name.lower() not in ("apollo", "hyderabad", "please"):
                    extracted["customer_name"] = name

        # Extract complaint type from keywords
        type_keywords = {
            "discolored": "Discoloration",
            "discoloration": "Discoloration",
            "broken": "Breakage",
            "cracked": "Cracked",
            "chipped": "Chipped",
            "contaminated": "Contamination",
            "contamination": "Contamination",
            "defective": "Defect",
            "expired": "Expired Product",
            "wrong": "Wrong Product",
            "missing": "Missing Item",
            "damaged": "Damaged Packaging",
        }
        for keyword, complaint_type in type_keywords.items():
            if keyword in text_lower:
                extracted["complaint_type"] = complaint_type
                break

        

        # Extract complaint, manufacturing, and expiry dates in YYYY-MM-DD format
        months_map = {
            "january": "01", "february": "02", "march": "03", "april": "04",
            "may": "05", "june": "06", "july": "07", "august": "08",
            "september": "09", "october": "10", "november": "11", "december": "12"
        }

        def convert_to_iso_date(date_text):
            """Convert 22 July 2026, July 22 2026, or 2026-07-22 to YYYY-MM-DD."""
            date_text = date_text.strip()

            # Format: 2026-07-22
            iso_match = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', date_text)
            if iso_match:
                return iso_match.group(1)

            # Format: 22 July 2026 or 22nd July 2026
            day_first_match = re.search(
                r'\b(\d{1,2})(?:st|nd|rd|th)?\s+'
                r'(January|February|March|April|May|June|July|August|September|October|November|December)'
                r'\s+(\d{4})\b',
                date_text,
                re.IGNORECASE
            )
            if day_first_match:
                day, month_name, year = day_first_match.groups()
                month = months_map[month_name.lower()]
                return f"{year}-{month}-{day.zfill(2)}"

            # Format: July 22, 2026
            month_first_match = re.search(
                r'\b(January|February|March|April|May|June|July|August|September|October|November|December)'
                r'\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b',
                date_text,
                re.IGNORECASE
            )
            if month_first_match:
                month_name, day, year = month_first_match.groups()
                month = months_map[month_name.lower()]
                return f"{year}-{month}-{day.zfill(2)}"

            return None

        # Extract Manufacturing Date
        manufacturing_match = re.search(
            r'(?:manufacturing\s+date|mfg\s+date|manufactured\s+on)'
            r'\s*(?:is|was|:)?\s*([^.\n]+)',
            text,
            re.IGNORECASE
        )
        if manufacturing_match:
            manufacturing_date = convert_to_iso_date(manufacturing_match.group(1))
            if manufacturing_date:
                extracted["manufacturing_date"] = manufacturing_date

        # Extract Expiry Date
        expiry_match = re.search(
            r'(?:expiry\s+date|expiration\s+date|expires?\s+on)'
            r'\s*(?:is|was|:)?\s*([^.\n]+)',
            text,
            re.IGNORECASE
        )
        if expiry_match:
            expiry_date = convert_to_iso_date(expiry_match.group(1))
            if expiry_date:
                extracted["expiry_date"] = expiry_date

        # Extract Complaint Date
        complaint_date_match = re.search(
            r'(?:complaint\s+date|reported\s+on|report\s+date|date\s+reported|date\s+received)'
            r'\s*(?:is|was|:)?\s*([^.\n]+)',
            text,
            re.IGNORECASE
        )
        if complaint_date_match:
            complaint_date = convert_to_iso_date(complaint_date_match.group(1))
            if complaint_date:
                extracted["complaint_date"] = complaint_date

        # Extract quantity
        qty_match = re.search(r'(\d+)\s*(?:capsules|tablets|units|vials|bottles|boxes|packs)', text_lower)
        if qty_match:
            extracted["affected_quantity"] = qty_match.group(0)

        return extracted

    async def _extract_edits(self, text: str) -> dict:
        """Extract updated fields from a correction/edit message."""
        updated = {}
        text_lower = text.lower()

        import re

        # Batch number
        batch_match = re.search(r'(?:batch|lot)\s*(?:number|no|#)?\s*[:]?\s*(?:is|was|changed\s+to)?\s*([A-Za-z0-9\-]{5,})', text_lower)
        if batch_match:
            updated["batch_lot_number"] = batch_match.group(1)

        # Quantity
        qty_match = re.search(r'(?:quantity|qty|affected)\s*(?:is|was)?\s*(\d+\s*(?:kg|g|ml|l|units|capsules|tablets)?)', text_lower)
        if qty_match:
            updated["affected_quantity"] = qty_match.group(1)

        # Product name
        if "product" in text_lower and "name" in text_lower:
            name_match = re.search(r'(?:product\s*name|product)\s*(?:is|was)?\s*["\']?([A-Za-z0-9\s\-]+)["\']?', text)
            if name_match:
                updated["product_name"] = name_match.group(1).strip()

        # Date fields
        date_match = re.search(r'(?:date|manufacturing|expiry|expiration)\s*(?:is|was)?\s*(\d{4}-\d{2}-\d{2})', text_lower)
        if date_match:
            date_val = date_match.group(1)
            if "manufacturing" in text_lower or "mfg" in text_lower:
                updated["manufacturing_date"] = date_val
            elif "expiry" in text_lower or "expiration" in text_lower or "exp" in text_lower:
                updated["expiry_date"] = date_val

        return updated

    async def process_message(
        self,
        thread_id: str,
        message: str,
        msg_type: str = "text",
        prior_state: dict | None = None,
    ) -> dict:
        """Process a user message through the agent graph."""
        messages = [{"content": message, "type": msg_type, "role": "user"}]
        complaint_state = None
        current_complaint_id = None
        tool_calls = []
        ai_response = ""
        needs_assessment_update = False

        if prior_state:
            messages = prior_state.get("messages", []) + messages
            complaint_state = prior_state.get("complaint_state")
            current_complaint_id = prior_state.get("current_complaint_id")
            tool_calls = prior_state.get("tool_calls", [])
            ai_response = prior_state.get("ai_response", "")
            needs_assessment_update = prior_state.get("needs_assessment_update", False)

        initial_state: AgentState = {
            "thread_id": thread_id,
            "messages": messages,
            "complaint_state": complaint_state,
            "current_complaint_id": current_complaint_id,
            "tool_calls": tool_calls,
            "ai_response": ai_response,
            "needs_assessment_update": needs_assessment_update,
        }

        try:
            result = await self.graph.ainvoke(initial_state)
            final_complaint_state = result.get("complaint_state") or complaint_state
            final_current_complaint_id = result.get("current_complaint_id") or current_complaint_id
            final_tool_calls = result.get("tool_calls", tool_calls)
            thread_state = {
                "messages": messages,
                "complaint_state": final_complaint_state,
                "current_complaint_id": final_current_complaint_id,
                "tool_calls": final_tool_calls,
                "ai_response": result.get("ai_response", ""),
                "needs_assessment_update": result.get("needs_assessment_update", False),
            }
            return {
                "ai_response": result.get("ai_response", "I've processed your request."),
                "complaint_state": final_complaint_state,
                "current_complaint_id": final_current_complaint_id,
                "tool_calls": final_tool_calls,
                "thread_state": thread_state,
            }
        except Exception as e:
            return {
                "ai_response": f"I encountered an error processing your request: {str(e)}",
                "complaint_state": complaint_state,
                "current_complaint_id": current_complaint_id,
                "tool_calls": tool_calls,
                "thread_state": prior_state or initial_state,
            }
