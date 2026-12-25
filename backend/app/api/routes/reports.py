from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import ForensicReportItem, CreateReportRequest
from app.core.security import get_current_user
from app.services.report_service import get_reports_list, get_report_by_id, create_report_from_analysis

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("", response_model=List[ForensicReportItem], summary="Get Forensic Reports List")
async def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_reports_list(db=db, user_id=current_user.id)

@router.get("/{id}", response_model=ForensicReportItem, summary="Get Report Details")
async def get_report(
    id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = get_report_by_id(db=db, report_id=id, user_id=current_user.id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Report '{id}' not found."}
        )
    return report

@router.post("", response_model=ForensicReportItem, status_code=status.HTTP_201_CREATED, summary="Create Forensic Certificate from Analysis")
async def create_report(
    req: CreateReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not req.analysis_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_REQUEST", "message": "Analysis ID is required to generate a forensic report."}
        )
    return create_report_from_analysis(
        db=db,
        user_id=current_user.id,
        analysis_id=req.analysis_id,
        title=req.title
    )
