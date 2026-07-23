from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.complaint_service import ComplaintService
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate, ComplaintResponse

router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.post("/", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
async def create_complaint(
    data: ComplaintCreate,
    db: AsyncSession = Depends(get_db),
):
    service = ComplaintService(db)
    complaint = await service.create_complaint(data)
    return complaint.to_dict()


@router.get("/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint(
    complaint_id: str,
    db: AsyncSession = Depends(get_db),
):
    service = ComplaintService(db)
    complaint = await service.get_complaint(complaint_id)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found",
        )
    return complaint.to_dict()


@router.patch("/{complaint_id}", response_model=ComplaintResponse)
async def update_complaint(
    complaint_id: str,
    data: ComplaintUpdate,
    db: AsyncSession = Depends(get_db),
):
    service = ComplaintService(db)
    complaint = await service.update_complaint(complaint_id, data)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found",
        )
    return complaint.to_dict()


@router.get("/{complaint_id}/risk-assessments", response_model=list[dict])
async def get_risk_assessments(
    complaint_id: str,
    db: AsyncSession = Depends(get_db),
):
    service = ComplaintService(db)
    assessments = await service.get_risk_assessments(complaint_id)
    return [a.to_dict() for a in assessments]