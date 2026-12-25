import time
import uuid
import json
import hashlib
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.core.logging import logger
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine
from app.models.schemas import AnalysisResponsePayload, ModalityBreakdown, ForensicArtifact
from app.models.db_models import PredictionHistory

def process_text_analysis(
    text: str,
    user_id: str,
    confidence_threshold: float,
    db: Session,
    model_name: str = "tfidf_lr"
) -> AnalysisResponsePayload:
    """
    Primary and ONLY active text detection engine in AUTHENTIQ-AI.
    Executes the trained TF-IDF + Logistic Regression pipeline (ai_text_classifier.joblib).
    All incoming text detection requests use this pipeline for prediction, confidence,
    and class probabilities, supplemented by rich forensic telemetry artifacts.
    """
    start_time = time.perf_counter()
    analysis_id = f"txt-{uuid.uuid4().hex[:8]}"

    # Calculate SHA-256 hash of text snippet
    sha256_hash = f"sha256:{hashlib.sha256(text.strip().encode('utf-8')).hexdigest()}"
    total_words = len(text.split())

    # =========================================================================
    # ACTIVE ENGINE: TF-IDF + Logistic Regression Pipeline (ai_text_classifier.joblib)
    # =========================================================================
    if not model_manager.text_service or not getattr(model_manager.text_service, "is_classifier_loaded", False):
        if settings.DEMO_MODE:
            logger.warning("TF-IDF text classifier requested but not loaded; generating demo response.")
            return _generate_demo_response(text, analysis_id, user_id, confidence_threshold, sha256_hash, total_words, start_time, db)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_UNAVAILABLE",
                "message": "TF-IDF + Logistic Regression text detection engine (ai_text_classifier.joblib) is unavailable."
            }
        )

    try:
        t_inf_start = time.perf_counter()
        clf_results = model_manager.text_service.predict_classifier(text)
        t_inf_ms = (time.perf_counter() - t_inf_start) * 1000.0
        model_manager.record_latency("text", t_inf_ms)

        raw_pred = clf_results.get("raw_prediction", "Human")
        fake_prob = float(clf_results.get("fake_prob", 0.5))
        human_prob = float(clf_results.get("human_prob", 0.5))

        is_ai = (fake_prob >= 0.5)
        verdict = "AI-GENERATED" if is_ai else "REAL / AUTHENTIC"
        prediction = verdict

        ai_score = round(max(1.0, min(99.0, fake_prob * 100.0)), 1)
        authentic_score = round(max(1.0, min(99.0, human_prob * 100.0)), 1)
        confidence_score = ai_score if is_ai else authentic_score
        confidence = fake_prob if is_ai else human_prob

        is_low_confidence = (confidence_score < confidence_threshold)
        warning = (
            f"Low Confidence Detection: The analysis confidence ({confidence_score}%) is below the verification threshold ({confidence_threshold}%). Further forensic inspection recommended."
            if is_low_confidence
            else None
        )

        class_probs = {
            "AI-GENERATED": round(fake_prob, 4),
            "REAL / AUTHENTIC": round(human_prob, 4),
            "AI": round(fake_prob, 4),
            "Human": round(human_prob, 4),
            "FAKE": round(fake_prob, 4),
            "REAL": round(human_prob, 4)
        }

        # Compute linguistic anomalies for artifact richness
        ling = model_manager.text_service.calculate_linguistic_anomalies(text)
        entropy_score = ling.get("entropy_score", 50.0)
        entropy_anomaly = ling.get("entropy_anomaly", 20.0)
        sentence_var = ling.get("sentence_variation", 50.0)
        burstiness_anomaly = ling.get("burstiness_anomaly", 20.0)
        sentence_count = ling.get("sentence_count", 0)
        markers_found = ling.get("markers_found", 0)
        hallmark_anomaly = ling.get("hallmark_anomaly", 0.0)

        breakdown = ModalityBreakdown(text=ai_score, image=None, audio=None, video=None)

        artifacts = [
            ForensicArtifact(
                name="TF-IDF + Logistic Regression AI Probability",
                description=f"Supervised model probability ({round(fake_prob * 100, 1)}%) predicting {verdict} ({raw_pred})",
                anomalyScore=ai_score
            ),
            ForensicArtifact(
                name="TF-IDF + Logistic Regression Human Consistency",
                description=f"Supervised model human consistency probability ({round(human_prob * 100, 1)}%)",
                anomalyScore=round(max(1.0, min(99.0, (1.0 - human_prob) * 100.0)), 1)
            ),
            ForensicArtifact(
                name="Lexical Diversity & Token Entropy",
                description=f"Shannon entropy ({entropy_score}%) evaluating vocabulary distribution and repetition",
                anomalyScore=round(max(1.0, min(99.0, entropy_anomaly)), 1)
            ),
            ForensicArtifact(
                name="Sentence Cadence & Burstiness",
                description=f"Sentence length variance ({sentence_var}%) evaluated across {sentence_count} sentences",
                anomalyScore=round(max(1.0, min(99.0, burstiness_anomaly)), 1)
            )
        ]

        if markers_found > 0:
            artifacts.append(
                ForensicArtifact(
                    name="AI Discourse Markers & Rhetorical Clichés",
                    description=f"Detected {markers_found} characteristic AI transition marker patterns",
                    anomalyScore=round(max(1.0, min(99.0, hallmark_anomaly)), 1)
                )
            )

        if is_ai:
            summary = (
                f"TF-IDF + Logistic Regression model detected AI-generated synthetic language patterns "
                f"({confidence_score}% confidence, {ai_score}% AI probability across {total_words} words)."
            )
        else:
            summary = (
                f"TF-IDF + Logistic Regression model verified authentic human writing patterns "
                f"({confidence_score}% confidence, {authentic_score}% authentic probability across {total_words} words)."
            )

        indicators_list = [
            f"Verdict: {verdict}",
            f"Confidence: {confidence_score}%",
            f"AI Probability: {ai_score}%",
            f"Authentic Probability: {authentic_score}%",
            f"Prediction: {prediction} ({raw_pred})",
            f"Words: {total_words}",
            f"Engine: TF-IDF + Logistic Regression"
        ]

        proc_time = round(time.perf_counter() - start_time, 3)
        processed_at = datetime.now(timezone.utc).isoformat()
        size_formatted = f"{total_words} words ({len(text)} chars)"

        db_history = PredictionHistory(
            id=f"scan-{uuid.uuid4().hex[:8]}",
            analysis_id=analysis_id,
            user_id=user_id,
            type="Text",
            filename=f"Text_Snippet_{total_words}_words.txt",
            verdict=verdict,
            confidence_score=confidence_score,
            text_score=ai_score,
            image_score=None,
            audio_score=None,
            video_score=None,
            summary=summary,
            artifacts_json=json.dumps([a.model_dump() for a in artifacts]),
            indicators_json=json.dumps(indicators_list),
            processing_time=proc_time,
            engine_mode="real",
            file_size_formatted=size_formatted,
            file_hash=sha256_hash
        )
        db.add(db_history)
        db.commit()
        db.refresh(db_history)

        return AnalysisResponsePayload(
            success=True,
            analysisId=analysis_id,
            type="text",
            verdict=verdict,
            confidenceScore=confidence_score,
            breakdown=breakdown,
            summary=summary,
            artifacts=artifacts,
            fileHash=sha256_hash,
            fileSizeFormatted=size_formatted,
            processingTime=proc_time,
            processedAt=processed_at,
            engineMode="real",
            prediction=prediction,
            confidence=round(confidence, 4),
            class_probabilities=class_probs,
            classProbabilities=class_probs,
            is_low_confidence=is_low_confidence,
            warning=warning,
            ai_probability=ai_score,
            authentic_probability=authentic_score,
        )
    except Exception as e:
        logger.error(f"Error in TF-IDF text analysis: {e}")
        if settings.DEMO_MODE:
            return _generate_demo_response(text, analysis_id, user_id, confidence_threshold, sha256_hash, total_words, start_time, db)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "PROCESSING_ERROR", "message": f"Error executing text classifier inference: {str(e)}"}
        )


def _generate_demo_response(text, analysis_id, user_id, confidence_threshold, sha256_hash, total_words, start_time, db):
    """Fallback generator in demo mode."""
    ai_score = 75.0
    authentic_score = 25.0
    is_ai = True
    verdict = "AI-GENERATED"
    confidence_score = ai_score
    is_low_confidence = (confidence_score < confidence_threshold)
    warning = (
        f"Low Confidence Detection: The analysis confidence ({confidence_score}%) is below the verification threshold ({confidence_threshold}%)."
        if is_low_confidence
        else None
    )

    breakdown = ModalityBreakdown(text=ai_score, image=None, audio=None, video=None)
    artifacts = [
        ForensicArtifact(
            name="TF-IDF + Logistic Regression AI Probability",
            description="Demo simulated probability (75.0%) predicting AI-GENERATED",
            anomalyScore=75.0
        ),
        ForensicArtifact(
            name="Lexical Diversity & Token Entropy",
            description="Shannon entropy (70.0%) evaluating vocabulary distribution",
            anomalyScore=65.0
        )
    ]
    summary = "TF-IDF + Logistic Regression simulated demo analysis."
    indicators_list = [f"Verdict: {verdict}", f"Confidence: {confidence_score}%", f"Engine: demo"]
    proc_time = round(time.perf_counter() - start_time, 3)
    processed_at = datetime.now(timezone.utc).isoformat()
    size_formatted = f"{total_words} words ({len(text)} chars)"
    class_probs = {
        "AI-GENERATED": 0.75,
        "REAL / AUTHENTIC": 0.25,
        "AI": 0.75,
        "Human": 0.25,
        "FAKE": 0.75,
        "REAL": 0.25
    }

    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="text",
        verdict=verdict,
        confidenceScore=confidence_score,
        breakdown=breakdown,
        summary=summary,
        artifacts=artifacts,
        fileHash=sha256_hash,
        fileSizeFormatted=size_formatted,
        processingTime=proc_time,
        processedAt=processed_at,
        engineMode="demo",
        prediction=verdict,
        confidence=0.75,
        class_probabilities=class_probs,
        classProbabilities=class_probs,
        is_low_confidence=is_low_confidence,
        warning=warning,
        ai_probability=ai_score,
        authentic_probability=authentic_score,
    )


# =============================================================================
# BACKUP IMPLEMENTATIONS (PRESERVED AS BACKUP, NOT IN ACTIVE EXECUTION PATH)
# =============================================================================

def _backup_bananamind_text_analysis(
    text: str,
    user_id: str,
    confidence_threshold: float,
    db: Session,
    start_time: float,
    analysis_id: str,
    sha256_hash: str,
    total_words: int
) -> AnalysisResponsePayload:
    """
    PRESERVED BACKUP: BananaMind Causal LM AI Detection Mode.
    Removed from active execution path per architecture update. Kept as backup.
    """
    if not model_manager.banana_text_service or not model_manager.banana_text_service.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_UNAVAILABLE",
                "message": "BananaMind text detection model (BananaMind-2-AI-Detect) is unavailable or not loaded."
            }
        )

    t_inf_start = time.perf_counter()
    b_results = model_manager.banana_text_service.predict(text)
    t_inf_ms = (time.perf_counter() - t_inf_start) * 1000.0
    model_manager.record_latency("banana_text", t_inf_ms)

    prediction = b_results.get("prediction", "human")
    ai_prob = float(b_results.get("ai_probability", 0.0))
    human_prob = float(b_results.get("human_probability", 1.0 - ai_prob))
    fake_prob = ai_prob * 100.0
    engine_mode = "bananamind"

    score = round(max(1.0, min(99.0, fake_prob)), 1)
    verdict = fusion_engine.resolve_verdict(score, threshold=confidence_threshold, is_manipulated_type=False)
    breakdown = ModalityBreakdown(text=score, image=None, audio=None, video=None)

    artifacts = [
        ForensicArtifact(
            name="BananaMind Causal LM AI Probability",
            description=f"Token-level causal language model probability ({round(ai_prob * 100, 1)}%) evaluated via BananaMind-2-AI-Detect",
            anomalyScore=score
        ),
        ForensicArtifact(
            name="BananaMind Human Consistency Probability",
            description=f"Relative human generation likelihood ({round(human_prob * 100, 1)}%) derived from token logit distributions",
            anomalyScore=round(max(1.0, min(99.0, (1.0 - human_prob) * 100.0)), 1)
        )
    ]

    summary = f"BananaMind causal language model evaluated text with {score}% synthetic probability."
    indicators_list = [f"Verdict: {verdict}", f"Confidence: {score}%", f"Engine: BananaMind-2-AI-Detect"]
    proc_time = round(time.perf_counter() - start_time, 3)
    processed_at = datetime.now(timezone.utc).isoformat()
    size_formatted = f"{total_words} words ({len(text)} chars)"
    mapped_p = "FAKE" if prediction.lower() == "ai" else "REAL"
    b_class_probs = {"AI": round(ai_prob, 4), "Human": round(human_prob, 4), "FAKE": round(ai_prob, 4), "REAL": round(human_prob, 4)}

    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="text",
        verdict=verdict,
        confidenceScore=score,
        breakdown=breakdown,
        summary=summary,
        artifacts=artifacts,
        fileHash=sha256_hash,
        fileSizeFormatted=size_formatted,
        processingTime=proc_time,
        processedAt=processed_at,
        engineMode=engine_mode,
        prediction=mapped_p,
        confidence=round(ai_prob if mapped_p == "FAKE" else human_prob, 4),
        class_probabilities=b_class_probs,
        classProbabilities=b_class_probs
    )


def _backup_heuristic_text_analysis(
    text: str,
    user_id: str,
    confidence_threshold: float,
    db: Session,
    start_time: float,
    analysis_id: str,
    sha256_hash: str,
    total_words: int
) -> AnalysisResponsePayload:
    """
    PRESERVED BACKUP: Stylometric Rules Mode.
    Removed from active execution path per architecture update. Kept as backup.
    """
    results = model_manager.text_service.calculate_linguistic_anomalies(text)
    fake_prob = results.get("fake_prob", 0.15) * 100.0
    entropy_anomaly = results.get("entropy_anomaly", 20.0)
    burstiness_anomaly = results.get("burstiness_anomaly", 20.0)
    score = round(max(1.0, min(99.0, fake_prob)), 1)
    verdict = fusion_engine.resolve_verdict(score, threshold=confidence_threshold, is_manipulated_type=False)
    breakdown = ModalityBreakdown(text=score, image=None, audio=None, video=None)

    artifacts = [
        ForensicArtifact(
            name="Lexical Diversity & Token Entropy",
            description="Shannon entropy evaluating vocabulary distribution",
            anomalyScore=round(max(1.0, min(99.0, entropy_anomaly)), 1)
        ),
        ForensicArtifact(
            name="Sentence Cadence & Burstiness",
            description="Sentence length variance",
            anomalyScore=round(max(1.0, min(99.0, burstiness_anomaly)), 1)
        ),
    ]

    mapped_pred = "FAKE" if score >= confidence_threshold else "REAL"
    p_fake = round(score / 100.0, 4)
    p_real = round(1.0 - p_fake, 4)
    heur_class_probs = {"AI": p_fake, "Human": p_real, "FAKE": p_fake, "REAL": p_real}

    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="text",
        verdict=verdict,
        confidenceScore=score,
        breakdown=breakdown,
        summary="Stylometric heuristic backup analysis.",
        artifacts=artifacts,
        fileHash=sha256_hash,
        fileSizeFormatted=f"{total_words} words",
        processingTime=round(time.perf_counter() - start_time, 3),
        processedAt=datetime.now(timezone.utc).isoformat(),
        engineMode="heuristic_backup",
        prediction=mapped_pred,
        confidence=p_fake if mapped_pred == "FAKE" else p_real,
        class_probabilities=heur_class_probs,
        classProbabilities=heur_class_probs
    )
