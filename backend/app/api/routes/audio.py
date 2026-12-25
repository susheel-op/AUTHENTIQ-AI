from typing import Optional
from fastapi import APIRouter, Depends, File, UploadFile, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import AnalysisResponsePayload
from app.core.security import get_current_user
from app.utils.file_utils import save_temp_file, cleanup_temp_file
from app.services.audio_service import process_audio_analysis

router = APIRouter(prefix="/detect", tags=["Detection"])

@router.post("/audio", response_model=AnalysisResponsePayload, summary="Analyze Audio File")
async def detect_audio(
    file: UploadFile = File(...),
    model: Optional[str] = Query(None, description="Audio detection model engine: 'cnn_v10' (default) or 'mlp' (fallback)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    temp_path, file_hash, file_size = await save_temp_file(file, "audio")
    try:
        response = process_audio_analysis(
            file_path=temp_path,
            original_filename=file.filename or "audio.wav",
            file_hash=file_hash,
            file_size_bytes=file_size,
            user_id=current_user.id,
            confidence_threshold=current_user.confidence_threshold or 75.0,
            db=db,
            model_type=model
        )
        return response
    finally:
        cleanup_temp_file(temp_path)
