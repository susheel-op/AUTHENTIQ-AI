from typing import Optional
from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import AnalysisResponsePayload
from app.core.security import get_current_user
from app.utils.file_utils import save_temp_file, cleanup_temp_file
from app.services.multimodal_service import process_multimodal_analysis

router = APIRouter(prefix="/detect", tags=["Detection"])

@router.post("/multimodal", response_model=AnalysisResponsePayload, summary="Analyze Multimodal Evidence Package")
async def detect_multimodal(
    text: Optional[str] = Form(None),
    imageFile: Optional[UploadFile] = File(None),
    audioFile: Optional[UploadFile] = File(None),
    videoFile: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    has_text = bool(text and text.strip())
    has_image = bool(imageFile and imageFile.filename)
    has_audio = bool(audioFile and audioFile.filename)
    has_video = bool(videoFile and videoFile.filename)

    if not has_text and not has_image and not has_audio and not has_video:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_REQUEST",
                "message": "At least one modality (text, imageFile, audioFile, or videoFile) must be provided."
            }
        )

    temp_paths = []
    file_hashes = {}
    image_path, audio_path, video_path = None, None, None

    try:
        if has_image:
            image_path, img_hash, _ = await save_temp_file(imageFile, "image")
            temp_paths.append(image_path)
            file_hashes["image"] = img_hash
            
        if has_audio:
            audio_path, aud_hash, _ = await save_temp_file(audioFile, "audio")
            temp_paths.append(audio_path)
            file_hashes["audio"] = aud_hash
            
        if has_video:
            video_path, vid_hash, _ = await save_temp_file(videoFile, "video")
            temp_paths.append(video_path)
            file_hashes["video"] = vid_hash

        response = process_multimodal_analysis(
            db=db,
            user_id=current_user.id,
            confidence_threshold=current_user.confidence_threshold or 75.0,
            text=text if has_text else None,
            image_path=image_path,
            audio_path=audio_path,
            video_path=video_path,
            file_hashes=file_hashes
        )
        return response
    finally:
        for p in temp_paths:
            cleanup_temp_file(p)
