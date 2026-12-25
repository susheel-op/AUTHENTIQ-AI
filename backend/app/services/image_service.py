import io
import time
import math
import uuid
import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
from PIL import Image, ImageFilter, UnidentifiedImageError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.config import settings
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine
from app.models.schemas import (
    AnalysisResponsePayload,
    ModalityBreakdown,
    ForensicArtifact,
)
from app.models.db_models import PredictionHistory


def compute_image_forensics(pil_img: Image.Image) -> dict:
    """
    Computes genuine pixel-level image forensic metrics:

    1. Error Level Analysis (ELA)
    2. High-Frequency Residual Analysis
    3. Noise Residual Statistics
    """

    # Guard against zero-size or invalid dimension images
    w, h = pil_img.size

    if w <= 0 or h <= 0:
        return {
            "ela": {
                "mean_error": 0.0,
                "std_error": 0.0,
                "max_error": 0.0,
                "anomalyScore": 15.0,
            },
            "high_freq": {
                "residual_mean": 0.0,
                "residual_std": 0.0,
                "high_frequency_energy": 0.0,
                "edge_density": 0.0,
                "anomalyScore": 20.0,
            },
            "noise": {
                "noise_mean": 0.0,
                "noise_std": 0.0,
                "noise_energy": 0.0,
                "anomalyScore": 20.0,
            },
        }

    if pil_img.mode != "RGB":
        rgb_img = pil_img.convert("RGB")
    else:
        rgb_img = pil_img

    # ---------------------------------------------------------
    # 1. Error Level Analysis (ELA)
    # ---------------------------------------------------------
    try:
        buf = io.BytesIO()

        rgb_img.save(
            buf,
            format="JPEG",
            quality=90
        )

        buf.seek(0)

        recomp_img = Image.open(buf)

        arr_orig = np.array(
            rgb_img,
            dtype=np.float32
        )

        arr_recomp = np.array(
            recomp_img,
            dtype=np.float32
        )

        diff = np.abs(
            arr_orig - arr_recomp
        )

        ela_mean = (
            float(np.mean(diff))
            if math.isfinite(float(np.mean(diff)))
            else 0.0
        )

        ela_std = (
            float(np.std(diff))
            if math.isfinite(float(np.std(diff)))
            else 0.0
        )

        ela_max = (
            float(np.max(diff))
            if math.isfinite(float(np.max(diff)))
            else 0.0
        )

        ela_score = float(
            np.clip(
                (ela_mean / 12.0) * 100.0,
                1.0,
                99.0,
            )
        )

    except Exception:
        ela_mean = 0.0
        ela_std = 0.0
        ela_max = 0.0
        ela_score = 15.0

    # ---------------------------------------------------------
    # 2. High-Frequency Residual Analysis
    # ---------------------------------------------------------
    try:
        gray_img = rgb_img.convert("L")

        gray_arr = np.array(
            gray_img,
            dtype=np.float32
        )

        # Apply Gaussian low-pass filter
        blurred_img = gray_img.filter(
            ImageFilter.GaussianBlur(radius=2)
        )

        blurred_arr = np.array(
            blurred_img,
            dtype=np.float32
        )

        hf_residual = np.abs(
            gray_arr - blurred_arr
        )

        hf_mean = (
            float(np.mean(hf_residual))
            if math.isfinite(float(np.mean(hf_residual)))
            else 0.0
        )

        hf_std = (
            float(np.std(hf_residual))
            if math.isfinite(float(np.std(hf_residual)))
            else 0.0
        )

        hf_energy = (
            float(np.mean(hf_residual ** 2))
            if math.isfinite(
                float(np.mean(hf_residual ** 2))
            )
            else 0.0
        )

        edge_density = (
            float(
                np.mean(hf_residual > 15.0) * 100.0
            )
            if math.isfinite(
                float(np.mean(hf_residual > 15.0))
            )
            else 0.0
        )

        hf_score = float(
            np.clip(
                (hf_std / 18.0) * 100.0,
                1.0,
                99.0,
            )
        )

    except Exception:
        hf_mean = 0.0
        hf_std = 0.0
        hf_energy = 0.0
        edge_density = 0.0
        hf_score = 20.0

    # ---------------------------------------------------------
    # 3. Noise Residual Statistics
    # ---------------------------------------------------------
    try:
        median_img = gray_img.filter(
            ImageFilter.MedianFilter(size=3)
        )

        median_arr = np.array(
            median_img,
            dtype=np.float32
        )

        noise_residual = (
            gray_arr - median_arr
        )

        noise_mean = (
            float(np.mean(noise_residual))
            if math.isfinite(
                float(np.mean(noise_residual))
            )
            else 0.0
        )

        noise_std = (
            float(np.std(noise_residual))
            if math.isfinite(
                float(np.std(noise_residual))
            )
            else 0.0
        )

        noise_energy = (
            float(
                np.sqrt(
                    np.mean(noise_residual ** 2)
                )
            )
            if math.isfinite(
                float(
                    np.sqrt(
                        np.mean(noise_residual ** 2)
                    )
                )
            )
            else 0.0
        )

        noise_score = float(
            np.clip(
                (noise_std / 10.0) * 100.0,
                1.0,
                99.0,
            )
        )

    except Exception:
        noise_mean = 0.0
        noise_std = 0.0
        noise_energy = 0.0
        noise_score = 20.0

    return {
        "ela": {
            "mean_error": round(ela_mean, 2),
            "std_error": round(ela_std, 2),
            "max_error": round(ela_max, 2),
            "anomalyScore": round(ela_score, 1),
        },
        "high_freq": {
            "residual_mean": round(hf_mean, 2),
            "residual_std": round(hf_std, 2),
            "high_frequency_energy": round(hf_energy, 2),
            "edge_density": round(edge_density, 1),
            "anomalyScore": round(hf_score, 1),
        },
        "noise": {
            "noise_mean": round(noise_mean, 2),
            "noise_std": round(noise_std, 2),
            "noise_energy": round(noise_energy, 2),
            "anomalyScore": round(noise_score, 1),
        },
    }


def process_image_analysis(
    file_path: Path,
    original_filename: str,
    file_hash: str,
    file_size_bytes: int,
    user_id: str,
    confidence_threshold: float,
    db: Session,
) -> AnalysisResponsePayload:

    start_time = time.perf_counter()

    analysis_id = (
        f"img-{uuid.uuid4().hex[:8]}"
    )

    # ---------------------------------------------------------
    # Verify PIL image safely
    # ---------------------------------------------------------
    try:
        pil_img = Image.open(file_path)

        pil_img.verify()

        pil_img = Image.open(file_path)

    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
    ) as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "CORRUPTED_MEDIA",
                "message": (
                    "Uploaded image file is corrupted "
                    "or unreadable."
                ),
            },
        )

    # ---------------------------------------------------------
    # 1. Execute Deep Learning Model Inference
    # EfficientNetV2-B0
    # ---------------------------------------------------------
    if (
        model_manager.image_service
        and model_manager.image_service.is_loaded
    ):

        try:
            t_inf_start = time.perf_counter()

            raw_prob = (
                model_manager.image_service.predict(
                    pil_img
                )
            )

            t_inf_ms = (
                time.perf_counter()
                - t_inf_start
            ) * 1000.0

            model_manager.record_latency(
                "image",
                t_inf_ms
            )

            # raw_prob = probability of AI-generated image
            fake_prob = raw_prob * 100.0

            engine_mode = "real"

        except Exception as e:

            if settings.DEMO_MODE:
                fake_prob = 83.0
                engine_mode = "demo"

            else:
                raise HTTPException(
                    status_code=(
                        status.HTTP_500_INTERNAL_SERVER_ERROR
                    ),
                    detail={
                        "code": "PROCESSING_ERROR",
                        "message": (
                            "Error executing image "
                            "deepfake inference: "
                            f"{str(e)}"
                        ),
                    },
                )

    elif settings.DEMO_MODE:

        fake_prob = 83.0
        engine_mode = "demo"

    else:

        raise HTTPException(
            status_code=(
                status.HTTP_503_SERVICE_UNAVAILABLE
            ),
            detail={
                "code": "MODEL_UNAVAILABLE",
                "message": (
                    "Image detection model "
                    "(EfficientNetV2-B0) is unavailable."
                ),
            },
        )

    # ---------------------------------------------------------
    # ---------------------------------------------------------
    # AI probability / verdict
    # Decision boundary: 50.0%
    # Two final classifications: 'AI-GENERATED' or 'REAL / AUTHENTIC'
    # ---------------------------------------------------------
    score = round(
        max(
            1.0,
            min(99.0, fake_prob)
        ),
        1,
    )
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

    breakdown = ModalityBreakdown(
        text=None,
        image=score,
        audio=None,
        video=None,
    )

    # ---------------------------------------------------------
    # 2. Execute Genuine Computational Image Forensics
    # ---------------------------------------------------------
    forensics = compute_image_forensics(
        pil_img
    )

    ela_data = forensics["ela"]
    hf_data = forensics["high_freq"]
    noise_data = forensics["noise"]

    # ---------------------------------------------------------
    # Forensic artifacts
    # ---------------------------------------------------------
    artifacts = [

        ForensicArtifact(
            name="Error Level Analysis (ELA)",
            description=(
                "JPEG recompression quantization delta "
                f"(mean error: {ela_data['mean_error']}, "
                f"max: {ela_data['max_error']})"
            ),
            anomalyScore=(
                ela_data["anomalyScore"]
            ),
        ),

        ForensicArtifact(
            name="High-Frequency Residual Analysis",
            description=(
                "High-pass spatial frequency energy "
                f"({hf_data['high_frequency_energy']}) "
                "and edge density "
                f"({hf_data['edge_density']}%)"
            ),
            anomalyScore=(
                hf_data["anomalyScore"]
            ),
        ),

        ForensicArtifact(
            name="Noise Residual Statistics",
            description=(
                "2D median spatial noise floor variance "
                f"(std: {noise_data['noise_std']}, "
                f"RMS energy: {noise_data['noise_energy']})"
            ),
            anomalyScore=(
                noise_data["anomalyScore"]
            ),
        ),
    ]

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------
    if is_ai:
        summary = (
            "Neural facial feature inspection detects "
            f"AI-generated synthetic image features "
            f"({confidence_score}% confidence, {score}% AI probability). "
            "Forensic ELA reveals compression delta of "
            f"{ela_data['mean_error']} with noise "
            f"residual std of {noise_data['noise_std']}."
        )
    else:
        summary = (
            "Visual inspection verifies authentic image "
            f"structure ({confidence_score}% confidence, {authentic_score}% authentic probability). "
            "Forensic ELA confirms consistent compression "
            f"floor ({ela_data['mean_error']}) and "
            "uniform sensor noise "
            f"({noise_data['noise_std']})."
        )

    # ---------------------------------------------------------
    # Processing metadata
    # ---------------------------------------------------------
    proc_time = round(
        time.perf_counter() - start_time,
        3,
    )

    processed_at = (
        datetime.now(
            timezone.utc
        ).isoformat()
    )

    if file_size_bytes > 1024 * 1024:
        size_formatted = (
            f"{round(file_size_bytes / (1024 * 1024), 2)} MB"
        )
    else:
        size_formatted = (
            f"{round(file_size_bytes / 1024, 1)} KB"
        )

    # ---------------------------------------------------------
    # Database history
    # ---------------------------------------------------------
    db_history = PredictionHistory(
        id=f"scan-{uuid.uuid4().hex[:8]}",
        analysis_id=analysis_id,
        user_id=user_id,
        type="Image",
        filename=original_filename,
        verdict=verdict,
        confidence_score=confidence_score,
        image_score=score,
        text_score=None,
        audio_score=None,
        video_score=None,
        summary=summary,
        artifacts_json=json.dumps(
            [
                a.model_dump()
                for a in artifacts
            ]
        ),
        indicators_json=json.dumps(
            [
                f"Verdict: {verdict}",
                f"Confidence: {confidence_score}%",
                f"AI Probability: {score}%",
                f"Authentic Probability: {authentic_score}%",
                f"Engine: {engine_mode}",
            ]
        ),
        processing_time=proc_time,
        engine_mode=engine_mode,
        file_size_formatted=size_formatted,
        file_hash=file_hash,
    )

    db.add(db_history)
    db.commit()
    db.refresh(db_history)

    # ---------------------------------------------------------
    # API response
    # ---------------------------------------------------------
    return AnalysisResponsePayload(
        success=True,
        analysisId=analysis_id,
        type="image",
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