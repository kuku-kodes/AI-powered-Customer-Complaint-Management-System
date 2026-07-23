import uuid
from datetime import datetime, date
from sqlalchemy import String, Text, Date, DateTime, Integer, Enum as SAEnum, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.database import Base


class ComplaintStatus(str, enum.Enum):
    PENDING_TRIAGE = "pending_triage"
    LOGGED = "logged"
    UNDER_INVESTIGATION = "under_investigation"
    CLOSED = "closed"


class ComplaintSource(str, enum.Enum):
    PHARMACY = "pharmacy"
    DISTRIBUTOR = "distributor"
    INTERNAL = "internal"
    CUSTOMER = "customer"
    OTHER = "other"


class SeverityLevel(str, enum.Enum):
    MINOR = "Minor"
    MAJOR = "Major"
    CRITICAL = "Critical"


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    status: Mapped[ComplaintStatus | None] = mapped_column(
        String(50), default=ComplaintStatus.PENDING_TRIAGE
    )

    # Origin & Customer
    complaint_source: Mapped[str | None] = mapped_column(String(50), nullable=True)
    customer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Product & Batch
    product_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_strength_grade: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    batch_lot_number: Mapped[str | None] = mapped_column(String(255), nullable=True)
    manufacturing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    affected_quantity: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Complaint Details
    complaint_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    complaint_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    detailed_description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # AI Metadata
    ai_severity: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ai_next_action: Mapped[str | None] = mapped_column(String(500), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    risk_assessments = relationship(
        "RiskAssessment", back_populates="complaint", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "status": self.status.value if isinstance(self.status, enum.Enum) else self.status,
            "complaint_source": self.complaint_source,
            "customer_name": self.customer_name,
            "product_name": self.product_name,
            "product_strength_grade": self.product_strength_grade,
            "batch_lot_number": self.batch_lot_number,
            "manufacturing_date": str(self.manufacturing_date) if self.manufacturing_date else None,
            "expiry_date": str(self.expiry_date) if self.expiry_date else None,
            "affected_quantity": self.affected_quantity,
            "complaint_type": self.complaint_type,
            "complaint_date": str(self.complaint_date) if self.complaint_date else None,
            "detailed_description": self.detailed_description,
            "ai_severity": self.ai_severity,
            "ai_next_action": self.ai_next_action,
            "ai_summary": self.ai_summary,
            "created_at": str(self.created_at) if self.created_at else None,
            "updated_at": str(self.updated_at) if self.updated_at else None,
        }