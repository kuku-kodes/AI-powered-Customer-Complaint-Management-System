import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE")
    )
    ai_severity: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ai_next_action: Mapped[str | None] = mapped_column(String(500), nullable=True)
    reasoning: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    complaint = relationship("Complaint", back_populates="risk_assessments")

    def to_dict(self):
        return {
            "id": self.id,
            "complaint_id": self.complaint_id,
            "ai_severity": self.ai_severity,
            "ai_next_action": self.ai_next_action,
            "reasoning": self.reasoning,
            "created_at": str(self.created_at) if self.created_at else None,
        }