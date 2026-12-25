from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import UserSettingsResponse, UserSettingsUpdateRequest
from app.core.security import get_current_user

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("", response_model=UserSettingsResponse, summary="Get Current User Engine Settings")
async def get_settings(current_user: User = Depends(get_current_user)):
    return UserSettingsResponse(
        confidenceThreshold=current_user.confidence_threshold or 75.0,
        zeroRetention=current_user.zero_retention if current_user.zero_retention is not None else True,
        email=current_user.email,
        name=current_user.name
    )

@router.post("", response_model=UserSettingsResponse, summary="Update User Engine & Sensitivity Settings")
async def update_settings(
    req: UserSettingsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if req.confidenceThreshold is not None:
        current_user.confidence_threshold = req.confidenceThreshold
    if req.zeroRetention is not None:
        current_user.zero_retention = req.zeroRetention
    if req.name is not None and req.name.strip():
        current_user.name = req.name.strip()

    db.commit()
    db.refresh(current_user)

    return UserSettingsResponse(
        confidenceThreshold=current_user.confidence_threshold,
        zeroRetention=current_user.zero_retention,
        email=current_user.email,
        name=current_user.name
    )
