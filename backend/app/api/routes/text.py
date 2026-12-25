from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import TextAnalysisRequest, AnalysisResponsePayload
from app.core.security import get_current_user
from app.services.text_service import process_text_analysis

router = APIRouter(prefix="/detect", tags=["Detection"])

@router.post("/text", response_model=AnalysisResponsePayload, summary="Analyze Text Content")
async def detect_text(
    req: TextAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Evaluates text for synthetic / AI-generated language patterns.
    Active engine: TF-IDF + Logistic Regression pipeline (ai_text_classifier.joblib).
    """
    if not req.text or not req.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_REQUEST", "message": "Text content cannot be empty."}
        )

    response = process_text_analysis(
        text=req.text,
        user_id=current_user.id,
        confidence_threshold=current_user.confidence_threshold or 75.0,
        db=db,
        model_name="tfidf_lr"
    )
    return response

@router.post("/text/classifier", response_model=AnalysisResponsePayload, summary="Analyze Text with TF-IDF + Logistic Regression")
async def detect_text_classifier(
    req: TextAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Dedicated endpoint for the TF-IDF + Logistic Regression classifier (ai_text_classifier.joblib).
    Directly evaluates AI vs Human probability, mapping AI -> FAKE and Human -> REAL.
    """
    if not req.text or not req.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_REQUEST", "message": "Text content cannot be empty."}
        )

    response = process_text_analysis(
        text=req.text,
        user_id=current_user.id,
        confidence_threshold=current_user.confidence_threshold or 75.0,
        db=db,
        model_name="tfidf_lr"
    )
    return response
