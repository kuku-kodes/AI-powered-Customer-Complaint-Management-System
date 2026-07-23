import uuid
from datetime import date, datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.complaint import Complaint, ComplaintStatus
from app.models.risk_assessment import RiskAssessment
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate


class ComplaintService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_complaint(self, data: ComplaintCreate) -> Complaint:
        complaint = Complaint(
            id=str(uuid.uuid4()),
            complaint_source=data.complaint_source,
            customer_name=data.customer_name,
            product_name=data.product_name,
            product_strength_grade=data.product_strength_grade,
            batch_lot_number=data.batch_lot_number,
            manufacturing_date=self._parse_date(data.manufacturing_date),
            expiry_date=self._parse_date(data.expiry_date),
            affected_quantity=data.affected_quantity,
            complaint_type=data.complaint_type,
            complaint_date=self._parse_date(data.complaint_date),
            detailed_description=data.detailed_description,
            ai_severity=data.ai_severity,
            ai_next_action=data.ai_next_action,
            ai_summary=data.ai_summary,
        )
        self.db.add(complaint)
        await self.db.flush()
        await self.db.refresh(complaint)
        return complaint

    async def get_complaint(self, complaint_id: str) -> Optional[Complaint]:
        result = await self.db.execute(
            select(Complaint).where(Complaint.id == complaint_id)
        )
        return result.scalar_one_or_none()

    async def update_complaint(
        self, complaint_id: str, data: ComplaintUpdate
    ) -> Optional[Complaint]:
        complaint = await self.get_complaint(complaint_id)
        if not complaint:
            return None

        update_data = data.model_dump(exclude_unset=True)
        
        # Map date fields
        if "manufacturing_date" in update_data:
            update_data["manufacturing_date"] = self._parse_date(
                update_data["manufacturing_date"]
            )
        if "expiry_date" in update_data:
            update_data["expiry_date"] = self._parse_date(update_data["expiry_date"])
        if "complaint_date" in update_data:
            update_data["complaint_date"] = self._parse_date(
                update_data["complaint_date"]
            )

        # Map status field
        if "status" in update_data and update_data["status"]:
            try:
                update_data["status"] = ComplaintStatus(update_data["status"])
            except ValueError:
                pass

        for key, value in update_data.items():
            setattr(complaint, key, value)

        complaint.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(complaint)
        return complaint

    async def add_risk_assessment(
        self,
        complaint_id: str,
        severity: str,
        next_action: str,
        reasoning: str,
    ) -> RiskAssessment:
        assessment = RiskAssessment(
            id=str(uuid.uuid4()),
            complaint_id=complaint_id,
            ai_severity=severity,
            ai_next_action=next_action,
            reasoning=reasoning,
        )
        self.db.add(assessment)
        await self.db.flush()
        await self.db.refresh(assessment)
        return assessment

    async def get_risk_assessments(
        self, complaint_id: str
    ) -> list[RiskAssessment]:
        result = await self.db.execute(
            select(RiskAssessment).where(
                RiskAssessment.complaint_id == complaint_id
            ).order_by(RiskAssessment.created_at.desc())
        )
        return result.scalars().all()

    def _parse_date(self, date_str: Optional[str]) -> Optional[date]:
        if not date_str:
            return None
        try:
            return date.fromisoformat(date_str)
        except (ValueError, TypeError):
            return None


# Factory functions for dependency injection
async def get_complaint_service(db: AsyncSession) -> ComplaintService:
    return ComplaintService(db)