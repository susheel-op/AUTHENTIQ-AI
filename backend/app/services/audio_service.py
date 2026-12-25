import time
import uuid
import json
from pathlib import Path
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine
from app.models.schemas import AnalysisResponsePayload, ModalityBreakdown, ForensicArtifact
from app.models.db_models import PredictionHistory

def process_audio_analysis(
    file_path: Path,
    original_filename: str,
    file_hash: str,
    file_size_bytes: int,
    user_id: str,
    confidence_threshold: float,
    db: Session,
    model_type: Optional[str] = None
) -> AnalysisResponsePayload:
    start_time = time.perf_counter()
    analysis_id = f"aud-{uuid.uuid4().hex[:8]}"
    
    forensic_data = {}
    if model_manager.audio_service and model_manager.audio_service.is_loaded:
        try:
            t_inf_start = time.perf_counter()
            fake_prob_raw, forensic_data = model_manager.audio_service.predict_with_forensics(
                str(file_path), model_type=model_type
            )
            t_inf_ms = (time.perf_counter() - t_inf_start) * 1000.0
            model_manager.record_latency("audio", t_inf_ms)
            
            fake_prob = fake_prob_raw * 100.0
            engine_mode = "real"
        except Exception as e:
            if settings.DEMO_MODE:
                fake_prob = 88.0
                engine_mode = "demo"
                forensic_data = {
                    "spectral": {"centroid_hz": 1200.0, "centroid_std": 240.0, "bandwidth_hz": 950.0, "bandwidth_std": 180.0, "rolloff_hz": 1800.0, "zero_crossing_rate": 0.045, "spectral_flatness": 0.0012, "anomalyScore": 45.0},
                    "harmonic": {"harmonic_energy_ratio": 95.0, "percussive_energy_ratio": 5.0, "anomalyScore": 15.0}
                }
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"code": "CORRUPTED_MEDIA", "message": f"Uploaded audio file could not be parsed: {str(e)}"}
                )
    elif settings.DEMO_MODE:
        fake_prob = 88.0
        engine_mode = "demo"
        forensic_data = {
            "spectral": {"centroid_hz": 1200.0, "centroid_std": 240.0, "bandwidth_hz": 950.0, "bandwidth_std": 180.0, "rolloff_hz": 1800.0, "zero_crossing_rate": 0.045, "spectral_flatness": 0.0012, "anomalyScore": 45.0},
            "harmonic": {"harmonic_energy_ratio": 95.0, "percussive_energy_ratio": 5.0, "anomalyScore": 15.0}
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"code": "MODEL_UNAVAILABLE", "message": "Audio detection model is unavailable."}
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

    breakdown = ModalityBreakdown(text=None, image=None, audio=score, video=None)
    
    spec_metrics = forensic_data.get("spectral", {})
    harm_metrics = forensic_data.get("harmonic", {})

    cent_val = spec_metrics.get("centroid_hz", 0.0)
    cent_std = spec_metrics.get("centroid_std", 0.0)
    bw_val = spec_metrics.get("bandwidth_hz", 0.0)
    rolloff_val = spec_metrics.get("rolloff_hz", 0.0)
    flat_val = spec_metrics.get("spectral_flatness", 0.0)
    harm_ratio = harm_metrics.get("harmonic_energy_ratio", 90.0)
    perc_ratio = harm_metrics.get("percussive_energy_ratio", 10.0)

    artifacts = [
        ForensicArtifact(
            name="Spectral Acoustic Distribution",
            description=f"Spectral centroid ({cent_val} Hz, std: {cent_std}), bandwidth ({bw_val} Hz), rolloff ({rolloff_val} Hz), flatness ({flat_val})",
            anomalyScore=spec_metrics.get("anomalyScore", 25.0)
        ),
        ForensicArtifact(
            name="Harmonic & Phase Energy Consistency",
            description=f"Harmonic-to-total energy proportion ({harm_ratio}%) across vocal resonance bands (percussive: {perc_ratio}%)",
            anomalyScore=harm_metrics.get("anomalyScore", 15.0)
        ),
    ]

    active_model_label = model_manager.audio_service.get_active_model_name(model_type) if model_manager.audio_service else "Audio Engine"

    if is_ai:
        summary = (
            f"Neural acoustic feature extraction ({active_model_label}) identifies AI-generated synthetic vocoder signatures "
            f"({confidence_score}% confidence, {score}% AI probability). "
            f"Spectral centroid at {cent_val} Hz with harmonic resonance ratio of {harm_ratio}%."
        )
    else:
        summary = (
            f"Acoustic feature analysis ({active_model_label}) verifies authentic human vocal tract resonances "
            f"({confidence_score}% confidence, {authentic_score}% authentic probability). "
            f"Spectral centroid at {cent_val} Hz with natural harmonic envelope ({harm_ratio}%)."
        )

    proc_time = round(time.perf_counter() - start_time, 3)
    processed_at = datetime.now(timezone.utc).isoformat()
    size_formatted = f"{round(file_size_bytes / (1024 * 1024), 2)} MB" if file_size_bytes > 1024*1024 else f"{round(file_size_bytes / 1024, 1)} KB"

    db_history = PredictionHistory(
        id=f"scan-{uuid.uuid4().hex[:8]}",
        analysis_id=analysis_id,
        user_id=user_id,
        type="Audio",
        filename=original_filename,
        verdict=verdict,
        confidence_score=confidence_score,
        audio_score=score,
        text_score=None,
        image_score=None,
        video_score=None,
        summary=summary,
        artifacts_json=json.dumps([a.model_dump() for a in artifacts]),
        indicators_json=json.dumps([
            f"Verdict: {verdict}",
            f"Confidence: {confidence_score}%",
            f"AI Probability: {score}%",
            f"Authentic Probability: {authentic_score}%",
            f"Engine: {engine_mode}",
            f"Model: {active_model_label}"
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
        type="audio",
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
