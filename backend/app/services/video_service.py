import time
import uuid
import json
from pathlib import Path
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine
from app.models.schemas import AnalysisResponsePayload, ModalityBreakdown, ForensicArtifact
from app.models.db_models import PredictionHistory

def process_video_analysis(
    file_path: Path,
    original_filename: str,
    file_hash: str,
    file_size_bytes: int,
    user_id: str,
    confidence_threshold: float,
    db: Session
) -> AnalysisResponsePayload:
    start_time = time.perf_counter()
    analysis_id = f"vid-{uuid.uuid4().hex[:8]}"
    
    if model_manager.video_service and model_manager.video_service.is_loaded:
        try:
            t_inf_start = time.perf_counter()
            results = model_manager.video_service.predict(str(file_path))
            t_inf_ms = (time.perf_counter() - t_inf_start) * 1000.0
            model_manager.record_latency("video", t_inf_ms)
            
            fake_prob = results.get("fake_prob", 0.85) * 100.0
            temporal_drift = results.get("temporal_drift", 0.0)
            sampled_frames = results.get("sampled_frames", 0)
            engine_mode = "real"
        except Exception as e:
            if settings.DEMO_MODE:
                fake_prob = 89.0
                temporal_drift = 12.4
                sampled_frames = 16
                engine_mode = "demo"
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"code": "PROCESSING_ERROR", "message": f"Error parsing video file: {str(e)}"}
                )
    elif settings.DEMO_MODE:
        fake_prob = 89.0
        temporal_drift = 12.4
        sampled_frames = 16
        engine_mode = "demo"
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"code": "MODEL_UNAVAILABLE", "message": "Video analysis engine dependencies are unavailable."}
        )

    score = round(max(1.0, min(99.0, fake_prob)), 1)
    authentic_score = round(100.0 - score, 1)

    is_ai = (score >= 50.0)
    verdict = "AI-GENERATED" if is_ai else "REAL / AUTHENTIC"
    confidence_score = score if is_ai else authentic_score

    is_low_confidence = (confidence_score < confidence_threshold)
    warning = (
        f"Low Confidence Detection: The analysis confidence ({confidence_score}%) is below the verification threshold ({confidence_threshold}%). Further forensic inspection recommended."
        if is_low_confidence
        else None
    )

    class_probs = {
        "AI-GENERATED": round(score / 100.0, 4),
        "REAL / AUTHENTIC": round(authentic_score / 100.0, 4),
        "AI": round(score / 100.0, 4),
        "Real": round(authentic_score / 100.0, 4),
    }

    # Strictly do NOT fabricate image/audio scores for video-only analysis
    breakdown = ModalityBreakdown(text=None, image=None, audio=None, video=score)
    
    artifacts = [
        ForensicArtifact(
            name="Sampled Frame Spatial Consistency",
            description=f"Evaluated across {sampled_frames} uniformly extracted video frames using deep visual feature models",
            anomalyScore=score
        ),
        ForensicArtifact(
            name="Temporal Prediction Drift",
            description=f"Inter-frame standard deviation of model predictions across {sampled_frames} sampled frames ({temporal_drift}%)",
            anomalyScore=round(min(99.0, max(1.0, temporal_drift * 2.0)), 1)
        ),
    ]

    if is_ai:
        summary = (
            f"Spatial deep features identify AI-generated video manipulation ({confidence_score}% confidence, {score}% AI probability). "
            f"Inter-frame prediction instability ({temporal_drift}% drift) detected across {sampled_frames} sampled frames."
        )
    else:
        summary = (
            f"Spatial coherence and frame-to-frame temporal stability ({temporal_drift}% drift) verify authentic video "
            f"({confidence_score}% confidence, {authentic_score}% authentic probability) across all {sampled_frames} evaluated frames."
        )

    proc_time = round(time.perf_counter() - start_time, 3)
    processed_at = datetime.now(timezone.utc).isoformat()
    size_formatted = f"{round(file_size_bytes / (1024 * 1024), 2)} MB" if file_size_bytes > 1024*1024 else f"{round(file_size_bytes / 1024, 1)} KB"

    db_history = PredictionHistory(
        id=f"scan-{uuid.uuid4().hex[:8]}",
        analysis_id=analysis_id,
        user_id=user_id,
        type="Video",
        filename=original_filename,
        verdict=verdict,
        confidence_score=confidence_score,
        video_score=score,
        image_score=None,
        audio_score=None,
        text_score=None,
        summary=summary,
        artifacts_json=json.dumps([a.model_dump() for a in artifacts]),
        indicators_json=json.dumps([
            f"Verdict: {verdict}",
            f"Confidence: {confidence_score}%",
            f"AI Probability: {score}%",
            f"Authentic Probability: {authentic_score}%",
            f"Sampled Frames: {sampled_frames}",
            f"Engine: {engine_mode}"
        ]),
        processing_time=proc_time,
        engine_mode=engine_mode,
        file_size_formatted=size_formatted,
        file_hash=file_hash
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)

    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="video",
        verdict=verdict,
        confidenceScore=confidence_score,
        breakdown=breakdown,
        summary=summary,
        artifacts=artifacts,
        fileHash=file_hash,
        fileSizeFormatted=size_formatted,
        processingTime=proc_time,
        processedAt=processed_at,
        engineMode=engine_mode,
        prediction=verdict,
        confidence=round(confidence_score / 100.0, 4),
        class_probabilities=class_probs,
        classProbabilities=class_probs,
        is_low_confidence=is_low_confidence,
        warning=warning,
        ai_probability=score,
        authentic_probability=authentic_score,
    )
