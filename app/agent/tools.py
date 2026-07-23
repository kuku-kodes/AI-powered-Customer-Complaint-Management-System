import json
import uuid
from typing import Any, Optional
from datetime import date, datetime

from app.schemas.complaint import ComplaintCreate, ComplaintUpdate
from app.services.complaint_service import ComplaintService
from sqlalchemy.ext.asyncio import AsyncSession
import uuid


class LogComplaintTool:
    """Tool for logging a new complaint from natural language input."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.service = ComplaintService(db)

    async def run(self, extracted_data: dict) -> dict:
        """Create a new complaint from extracted data."""
        data = ComplaintCreate(**extracted_data)
        complaint = await self.service.create_complaint(data)
        
        # Generate risk assessment
        severity, next_action, reasoning = self._assess_risk(extracted_data)
        
        await self.service.add_risk_assessment(
            complaint_id=complaint.id,
            severity=severity,
            next_action=next_action,
            reasoning=reasoning,
        )
        
        # Update complaint with AI assessment
        await self.service.update_complaint(
            complaint.id,
            ComplaintUpdate(
                ai_severity=severity,
                ai_next_action=next_action,
                ai_summary=reasoning,
            ),
        )
        
        return {
            "tool": "log_complaint",
            "complaint_id": str(complaint.id),
            "complaint": complaint.to_dict(),
            "risk_assessment": {
                "severity": severity,
                "next_action": next_action,
                "reasoning": reasoning,
            },
        }

    def _assess_risk(self, data: dict) -> tuple[str, str, str]:
        """Simple rule-based risk assessment (will be enhanced by AI)."""
        description = (data.get("detailed_description") or "").lower()
        complaint_type = (data.get("complaint_type") or "").lower()

        # Determine severity
        critical_keywords = ["death", "life-threatening", "severe injury", "contamination", "toxic", "patient safety"]
        major_keywords = ["discolored", "discoloration", "breakage", "cracked", "defect", "defective", "malfunction", "adverse", "reaction"]
        minor_keywords = ["cosmetic", "packaging", "label", "minor", "aesthetic", "print quality"]

        if any(kw in description for kw in critical_keywords):
            severity = "Critical"
            next_action = "Immediate recall and QA investigation required"
        elif any(kw in description for kw in major_keywords):
            severity = "Major"
            next_action = "Route to QA investigation"
        else:
            severity = "Minor"
            next_action = "Log for review"

        reasoning = (
            f"Based on the complaint description: '{data.get('detailed_description', '')}', "
            f"the AI has assessed this as {severity} severity. "
            f"Recommended action: {next_action}."
        )
        return severity, next_action, reasoning


class EditComplaintTool:
    """Tool for editing an existing complaint via natural language."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.service = ComplaintService(db)

    async def run(self, complaint_id: str, updated_fields: dict) -> dict:
        """Update only the fields provided by the user."""
        data = ComplaintUpdate(**updated_fields)

        complaint = await self.service.update_complaint(
            complaint_id,
            data,
        )

        if not complaint:
            return {
                "tool": "edit_complaint",
                "error": f"Complaint {complaint_id} not found",
            }

        # Recalculate risk if a field that affects risk changed.
        risk_fields = {
            "detailed_description",
            "complaint_type",
            "product_name",
            "affected_quantity",
        }

        risk_assessment = None

        if any(field in updated_fields for field in risk_fields):
            # Use the full updated complaint, not only the changed values.
            complaint_data = complaint.to_dict()

            severity, next_action, reasoning = self._assess_risk(
                complaint_data
            )

            complaint = await self.service.update_complaint(
                complaint_id,
                ComplaintUpdate(
                    ai_severity=severity,
                    ai_next_action=next_action,
                    ai_summary=reasoning,
                ),
            )

            await self.service.add_risk_assessment(
                complaint_id=complaint_id,
                severity=severity,
                next_action=next_action,
                reasoning=reasoning,
            )

            risk_assessment = {
                "severity": severity,
                "next_action": next_action,
                "reasoning": reasoning,
            }

        return {
            "tool": "edit_complaint",
            "complaint_id": str(complaint_id),
            "complaint": complaint.to_dict(),
            "risk_assessment": risk_assessment,
        }

    def _assess_risk(self, data: dict) -> tuple[str, str, str]:
        """Assess risk using the complete updated complaint."""
        description = (data.get("detailed_description") or "").lower()
        complaint_type = (data.get("complaint_type") or "").lower()
        combined_text = f"{description} {complaint_type}"

        critical_keywords = [
            "death",
            "life-threatening",
            "severe injury",
            "contamination",
            "toxic",
            "patient safety",
            "black particles",
        ]

        major_keywords = [
            "discolored",
            "discoloration",
            "breakage",
            "cracked",
            "defect",
            "defective",
            "malfunction",
            "adverse",
            "reaction",
            "missing item",
            "empty blister",
        ]

        if any(keyword in combined_text for keyword in critical_keywords):
            severity = "Critical"
            next_action = "Immediate recall and QA investigation required"

        elif any(keyword in combined_text for keyword in major_keywords):
            severity = "Major"
            next_action = "Route to QA investigation"

        else:
            severity = "Minor"
            next_action = "Log for review"

        reasoning = (
            f"Updated complaint assessed as {severity} severity. "
            f"Recommended action: {next_action}."
        )

        return severity, next_action, reasoning


class DocumentExtractionTool:
    """Tool for extracting structured data from uploaded documents."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.service = ComplaintService(db)

    async def run(self, extracted_text: str) -> dict:
        """Process extracted text and create/update complaint."""
        # Parse text for structured data
        parsed = self._parse_text(extracted_text)
        
        if not parsed:
            return {
                "tool": "document_extraction",
                "error": "Could not extract structured data from document",
                "extracted_text": extracted_text,
            }

        data = ComplaintCreate(**parsed)
        complaint = await self.service.create_complaint(data)

        severity, next_action, reasoning = self._assess_risk(parsed)
        await self.service.add_risk_assessment(
            complaint_id=complaint.id,
            severity=severity,
            next_action=next_action,
            reasoning=reasoning,
        )

        # Save risk values in the main complaint record too.
        complaint = await self.service.update_complaint(
            complaint.id,
            ComplaintUpdate(
                ai_severity=severity,
                ai_next_action=next_action,
                ai_summary=reasoning,
            ),
        )

        return {
            "tool": "document_extraction",
            "complaint_id": str(complaint.id),
            "complaint": complaint.to_dict(),
            "risk_assessment": {
                "severity": severity,
                "next_action": next_action,
                "reasoning": reasoning,
            },
        }

    def _parse_text(self, text: str) -> dict:
        """Extract complaint fields from PDF, DOCX, TXT, and email text."""
        import re

        if not text or text.startswith("[Error"):
            return {}

        parsed = {
            "detailed_description": text[:2000],
        }

        # Remove blank lines from extracted document text.
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        # Fields supported as:
        # Product: Amoxicillin
        # OR:
        # Product
        # Amoxicillin
        field_labels = {
            "product": "product_name",
            "product name": "product_name",
            "strength": "product_strength_grade",
            "product strength": "product_strength_grade",
            "product strength/grade": "product_strength_grade",
            "batch number": "batch_lot_number",
            "batch/lot number": "batch_lot_number",
            "batch": "batch_lot_number",
            "lot number": "batch_lot_number",
            "manufacturing date": "manufacturing_date",
            "mfg date": "manufacturing_date",
            "expiry date": "expiry_date",
            "expiration date": "expiry_date",
            "affected quantity": "affected_quantity",
            "quantity affected": "affected_quantity",
            "complaint type": "complaint_type",
            "complaint date": "complaint_date",
            "date received": "complaint_date",
        }

        for index, line in enumerate(lines):
            line_lower = line.lower()

            for label, field_name in field_labels.items():
                # Example: Product: Amoxicillin Capsules
                if line_lower.startswith(label + ":"):
                    value = line.split(":", 1)[1].strip()
                    if value:
                        parsed[field_name] = value

                # Example:
                # Product
                # Amoxicillin Capsules
                elif line_lower == label and index + 1 < len(lines):
                    parsed[field_name] = lines[index + 1]

        # Extract complaint source and customer/company name.
        pharmacy_match = re.search(
            r'\b([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3}\s+Pharmacy)\b',
            text
        )
        distributor_match = re.search(
            r'\b([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3}\s+Distributors?)\b',
            text
        )

        if pharmacy_match:
            parsed["complaint_source"] = "pharmacy"
            parsed["customer_name"] = pharmacy_match.group(1).strip()
        elif distributor_match:
            parsed["complaint_source"] = "distributor"
            parsed["customer_name"] = distributor_match.group(1).strip()
        elif "hospital" in text.lower():
            parsed["complaint_source"] = "hospital"

        # Convert "28 June 2026" to "2026-06-28".
        months = {
            "january": "01", "february": "02", "march": "03",
            "april": "04", "may": "05", "june": "06",
            "july": "07", "august": "08", "september": "09",
            "october": "10", "november": "11", "december": "12",
        }

        def convert_to_iso_date(value):
            iso_match = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', value)
            if iso_match:
                return iso_match.group(1)

            match = re.search(
                r'\b(\d{1,2})\s+'
                r'(January|February|March|April|May|June|July|August|September|October|November|December)'
                r'\s+(\d{4})\b',
                value,
                re.IGNORECASE,
            )
            if match:
                day, month_name, year = match.groups()
                return f"{year}-{months[month_name.lower()]}-{day.zfill(2)}"

            return value

        for field_name in [
            "manufacturing_date",
            "expiry_date",
            "complaint_date",
        ]:
            if parsed.get(field_name):
                parsed[field_name] = convert_to_iso_date(parsed[field_name])

        # Determine complaint type from the document description.
        text_lower = text.lower()

        if "discolor" in text_lower:
            parsed["complaint_type"] = "Discoloration"
        elif "empty blister" in text_lower or "missing tablet" in text_lower:
            parsed["complaint_type"] = "Missing Item"
        elif "contamination" in text_lower or "particles" in text_lower:
            parsed["complaint_type"] = "Contamination"
        elif "broken" in text_lower or "cracked" in text_lower:
            parsed["complaint_type"] = "Breakage"

        return parsed

    def _detect_source(self, text: str) -> str:
        """Return a valid complaint source value."""
        text_lower = text.lower()

        if "pharmacy" in text_lower:
            return "pharmacy"
        elif "distributor" in text_lower:
            return "distributor"
        elif "hospital" in text_lower or "clinic" in text_lower:
            return "hospital"
        elif "customer" in text_lower or "patient" in text_lower:
            return "customer"
        elif "internal" in text_lower or "quality assurance" in text_lower:
            return "internal"

        return "other"

    def _assess_risk(self, data: dict) -> tuple[str, str, str]:
        """Assess document complaint risk using description and complaint type."""
        description = (data.get("detailed_description") or "").lower()
        complaint_type = (data.get("complaint_type") or "").lower()
        product_name = (data.get("product_name") or "").lower()

        combined_text = f"{description} {complaint_type} {product_name}"

        critical_keywords = [
            "death",
            "life-threatening",
            "severe injury",
            "contamination",
            "contaminated",
            "toxic",
            "patient safety",
            "black particles",
            "foreign particles",
            "foreign material",
        ]

        major_keywords = [
            "discolored",
            "discoloration",
            "breakage",
            "broken",
            "cracked",
            "defect",
            "defective",
            "malfunction",
            "adverse",
            "reaction",
            "empty blister",
            "missing tablet",
            "missing item",
            "damaged packaging",
            "chipped",
        ]

        minor_keywords = [
            "faded",
            "print quality",
            "cosmetic",
            "aesthetic",
            "label issue",
            "minor packaging",
        ]

        if any(keyword in combined_text for keyword in critical_keywords):
            severity = "Critical"
            next_action = "Escalate immediately to QA and Pharmacovigilance"

        elif any(keyword in combined_text for keyword in major_keywords):
            severity = "Major"
            next_action = "Route to QA investigation"

        elif any(keyword in combined_text for keyword in minor_keywords):
            severity = "Minor"
            next_action = "Log and review during routine QA review"

        else:
            severity = "Minor"
            next_action = "Log for review"

        reasoning = (
            f"Document complaint assessed as {severity} severity. "
            f"Recommended action: {next_action}."
        )

        return severity, next_action, reasoning