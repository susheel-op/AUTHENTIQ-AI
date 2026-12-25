from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import AnalysisResponsePayload
from app.core.security import get_current_user
from app.utils.file_utils import save_temp_file, cleanup_temp_file
from app.services.video_service import process_video_analysis

router = APIRouter(prefix="/detect", tags=["Detection"])

@router.post("/video", response_model=AnalysisResponsePayload, summary="Analyze Video File")
async def detect_video(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    temp_path, file_hash, file_size = await save_temp_file(file, "video")
    try:
        response = process_video_analysis(
            file_path=temp_path,
            original_filename=file.filename or "video.mp4",
            file_hash=file_hash,
            file_size_bytes=file_size,
            user_id=current_user.id,
            confidence_threshold=current_user.confidence_threshold or 75.0,
            db=db
        )
        return response
    finally:
        cleanup_temp_file(temp_path)
