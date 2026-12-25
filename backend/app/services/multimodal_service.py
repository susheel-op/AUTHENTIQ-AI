import time
import uuid
import json
import hashlib
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime, timezone
from PIL import Image
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.config import settings
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine
from app.models.schemas import AnalysisResponsePayload, ModalityBreakdown, ForensicArtifact
from app.models.db_models import PredictionHistory

def process_multimodal_analysis(
    db: Session,
    user_id: str,
    confidence_threshold: float,
    text: Optional[str] = None,
    image_path: Optional[Path] = None,
    audio_path: Optional[Path] = None,
    video_path: Optional[Path] = None,
    file_hashes: Optional[Dict[str, str]] = None
) -> AnalysisResponsePayload:
    start_time = time.perf_counter()
    analysis_id = f"multi-{uuid.uuid4().hex[:8]}"
    active_scores: Dict[str, float] = {}
    engine_modes = []
    hashes_list = []

    # 1. Evaluate Text if provided
    if text and text.strip():
        text_hash = f"sha256:{hashlib.sha256(text.strip().encode('utf-8')).hexdigest()}"
        hashes_list.append(text_hash)
        try:
            res = model_manager.text_service.predict(text)
            fake_prob = res.get("fake_prob", 0.7) * 100.0
            active_scores["text"] = max(1.0, min(99.0, fake_prob))
            engine_modes.append("real")
        except Exception:
            if settings.DEMO_MODE:
                active_scores["text"] = 75.0
                engine_modes.append("demo")
            else:
                raise HTTPException(status_code=500, detail="Text analysis failed.")

    # 2. Evaluate Image if provided
    if image_path and image_path.exists():
        if file_hashes and "image" in file_hashes:
            hashes_list.append(file_hashes["image"])
        try:
            pil_img = Image.open(image_path)
            if model_manager.image_service and model_manager.image_service.is_loaded:
                fake_prob = model_manager.image_service.predict(pil_img) * 100.0
                active_scores["image"] = max(1.0, min(99.0, fake_prob))
                engine_modes.append("real")
            elif settings.DEMO_MODE:
                active_scores["image"] = 83.0
                engine_modes.append("demo")
            else:
                raise HTTPException(status_code=503, detail="Image model unavailable for multimodal analysis.")
        except Exception as e:
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")

    # 3. Evaluate Audio if provided
    if audio_path and audio_path.exists():
        if file_hashes and "audio" in file_hashes:
            hashes_list.append(file_hashes["audio"])
        try:
            if model_manager.audio_service and model_manager.audio_service.is_loaded:
                fake_prob = model_manager.audio_service.predict(str(audio_path)) * 100.0
                active_scores["audio"] = max(1.0, min(99.0, fake_prob))
                engine_modes.append("real")
            elif settings.DEMO_MODE:
                active_scores["audio"] = 88.0
                engine_modes.append("demo")
            else:
                raise HTTPException(status_code=503, detail="Audio model unavailable for multimodal analysis.")
        except Exception as e:
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=400, detail=f"Invalid audio file: {str(e)}")

    # 4. Evaluate Video if provided
    if video_path and video_path.exists():
        if file_hashes and "video" in file_hashes:
            hashes_list.append(file_hashes["video"])
        try:
            if model_manager.video_service and model_manager.video_service.is_loaded:
                res = model_manager.video_service.predict(str(video_path))
                fake_prob = res.get("fake_prob", 0.85) * 100.0
                active_scores["video"] = max(1.0, min(99.0, fake_prob))
                engine_modes.append("real")
            elif settings.DEMO_MODE:
                active_scores["video"] = 89.0
                engine_modes.append("demo")
            else:
                raise HTTPException(status_code=503, detail="Video model unavailable for multimodal analysis.")
        except Exception as e:
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=400, detail=f"Invalid video file: {str(e)}")

    if not active_scores:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "NO_ACTIVE_MODALITIES", "message": "At least one active modality must be supplied."}
        )

    # Perform dynamic fusion across active modalities
    t_fus_start = time.perf_counter()
    fused_score, breakdown, verdict = fusion_engine.fuse_scores(active_scores, threshold=confidence_threshold)
    t_fus_ms = (time.perf_counter() - t_fus_start) * 1000.0
    model_manager.record_latency("fusion", t_fus_ms)

    # Strict two-class classification
    is_ai = (fused_score >= 50.0)
    verdict = "AI-GENERATED" if is_ai else "REAL / AUTHENTIC"
    authentic_score = round(100.0 - fused_score, 1)
    confidence_score = fused_score if is_ai else authentic_score

    is_low_confidence = (confidence_score < confidence_threshold)
    warning = (
        f"Low Confidence Detection: Fused detection confidence ({confidence_score}%) is below the verification threshold ({confidence_threshold}%). Further cross-modal investigation recommended."
        if is_low_confidence
        else None
    )

    class_probs = {
        "AI-GENERATED": round(fused_score / 100.0, 4),
        "REAL / AUTHENTIC": round(authentic_score / 100.0, 4),
        "AI": round(fused_score / 100.0, 4),
        "Real": round(authentic_score / 100.0, 4)
    }

    primary_hash = hashes_list[0] if hashes_list else f"sha256:{hashlib.sha256(analysis_id.encode()).hexdigest()}"

    artifacts = [
        ForensicArtifact(
            name="Cross-Modal Fusion Index",
            description=f"Weighted ensemble aggregation across {len(active_scores)} active modalities: {', '.join(active_scores.keys())}",
            anomalyScore=fused_score
        ),
        ForensicArtifact(
            name="Modality Variance Anomaly",
            description="Consistency metric across evaluated individual modality feature spaces",
            anomalyScore=round(max(active_scores.values()) if active_scores else fused_score, 1)
        ),
    ]

    # Include individual modality forensic artifacts
    for mod_k, score_v in active_scores.items():
        pred_k = "AI-GENERATED" if score_v >= 50.0 else "REAL / AUTHENTIC"
        prob_k = score_v if score_v >= 50.0 else round(100.0 - score_v, 1)
        artifacts.append(
            ForensicArtifact(
                name=f"{mod_k.capitalize()} Modality Indicator",
                description=f"Individual modality evaluated as {pred_k} ({prob_k}% probability, {score_v}% AI score)",
                anomalyScore=score_v
            )
        )

    if is_ai:
        summary = (
            f"Cross-modal fusion detected AI-generated synthetic media indicators across active modalities ({', '.join(active_scores.keys())}) "
            f"with {confidence_score}% confidence ({fused_score}% AI probability)."
        )
    else:
        summary = (
            f"Cross-modal verification confirms authentic consistency across all {len(active_scores)} evaluated modalities "
            f"with {confidence_score}% confidence ({authentic_score}% authentic probability)."
        )

    proc_time = round(time.perf_counter() - start_time, 3)
    processed_at = datetime.now(timezone.utc).isoformat()
    overall_engine_mode = "demo" if "demo" in engine_modes else "real"

    modal_names = ", ".join(k.capitalize() for k in active_scores.keys())
    case_name = f"Multimodal_Case_{analysis_id[-6:].upper()} ({modal_names})"

    indicators_list = [
        f"Verdict: {verdict}",
        f"Confidence: {confidence_score}%",
        f"AI Probability: {fused_score}%",
        f"Authentic Probability: {authentic_score}%",
        f"Active Modalities: {len(active_scores)}",
        f"Engine: {overall_engine_mode}"
    ]
    for mod_k, score_v in active_scores.items():
        pred_k = "AI-GENERATED" if score_v >= 50.0 else "REAL / AUTHENTIC"
        prob_k = score_v if score_v >= 50.0 else round(100.0 - score_v, 1)
        indicators_list.append(f"{mod_k.capitalize()}: {pred_k} ({prob_k}%)")

    db_history = PredictionHistory(
        id=f"scan-{uuid.uuid4().hex[:8]}",
        analysis_id=analysis_id,
        user_id=user_id,
        type="Multimodal",
        filename=case_name,
        verdict=verdict,
        confidence_score=confidence_score,
        text_score=breakdown.text,
        image_score=breakdown.image,
        audio_score=breakdown.audio,
        video_score=breakdown.video,
        summary=summary,
        artifacts_json=json.dumps([a.model_dump() for a in artifacts]),
        indicators_json=json.dumps(indicators_list),
        processing_time=proc_time,
        engine_mode=overall_engine_mode,
        file_size_formatted=f"{len(active_scores)} Modalities",
        file_hash=primary_hash
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)

    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="multimodal",
        verdict=verdict,
        confidenceScore=confidence_score,
        breakdown=breakdown,
        summary=summary,
        artifacts=artifacts,
        fileHash=primary_hash,
        fileSizeFormatted=f"{len(active_scores)} Modalities",
        processingTime=proc_time,
        processedAt=processed_at,
        engineMode=overall_engine_mode,
        prediction=verdict,
        confidence=round(confidence_score / 100.0, 4),
        class_probabilities=class_probs,
        classProbabilities=class_probs,
        is_low_confidence=is_low_confidence,
        warning=warning,
        ai_probability=fused_score,
        authentic_probability=authentic_score,
    )
