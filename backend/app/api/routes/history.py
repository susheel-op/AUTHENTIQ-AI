from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import RecentAnalysisItem
from app.core.security import get_current_user
from app.services.history_service import get_history_items, get_history_by_id, delete_history_by_id

router = APIRouter(prefix="/history", tags=["History"])

@router.get("", response_model=List[RecentAnalysisItem], summary="Get Recent Analyses History")
async def list_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_history_items(
        db=db,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        type_filter=type
    )

@router.get("/{id}", summary="Get History Record Details")
async def get_history_detail(
    id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = get_history_by_id(db, id, user_id=current_user.id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Analysis record '{id}' not found."}
        )
    return {
        "id": item.id,
        "analysisId": item.analysis_id,
        "type": item.type,
        "fileName": item.filename,
        "verdict": item.verdict,
        "confidenceScore": item.confidence_score,
        "scores": {
            "text": item.text_score,
            "image": item.image_score,
            "audio": item.audio_score,
            "video": item.video_score,
        },
        "summary": item.summary,
        "processingTime": item.processing_time,
        "engineMode": item.engine_mode,
        "fileSize": item.file_size_formatted,
        "fileHash": item.file_hash,
        "created_at": item.created_at.isoformat() if item.created_at else None
    }

@router.delete("/{id}", summary="Delete History Record")
async def delete_history(
    id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    success = delete_history_by_id(db, id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Analysis record '{id}' not found."}
        )
    return {"success": True, "message": f"Record '{id}' deleted successfully."}
