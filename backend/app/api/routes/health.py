from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.ml.model_manager import model_manager
from app.models.database import get_db
from app.models.db_models import PredictionHistory
from app.models.schemas import SystemOverviewData, EngineHealthItem, EngineStatusDetail

router = APIRouter(tags=["Health & System"])

@router.get("/health", summary="Basic Health Check")
async def health_check():
    """
    Returns genuine runtime operational health for all multimodal forensic engines.
    Reflects actual loaded states, dynamic latency benchmarks, and overall health status.
    """
    detailed = model_manager.get_detailed_status()
    return {
        "status": detailed["status"],
        "service": "AUTHENTIQ AI Backend",
        "version": "1.0.0",
        "healthScore": detailed["healthScore"],
        "readyEngines": detailed["readyEngines"],
        "totalEngines": detailed["totalEngines"],
        "device": detailed["device"],
        "timestamp": detailed["timestamp"],
        "engines": detailed["engines"]
    }

@router.get("/system/status", response_model=SystemOverviewData, summary="System Operational Status")
async def system_status(db: Session = Depends(get_db)):
    """
    Returns system operational status populated with dynamic engine readiness,
    real measured runtime latencies, and active database statistics.
    """
    detailed = model_manager.get_detailed_status()
    engines_data = detailed.get("engines", {})

    txt_info = engines_data.get("text", {})
    img_info = engines_data.get("image", {})
    aud_info = engines_data.get("audio", {})
    vid_info = engines_data.get("video", {})
    fus_info = engines_data.get("fusion", {})

    def format_latency(lat_val):
        if lat_val is not None and lat_val >= 0:
            return f"{round(lat_val, 1)}ms"
        return "N/A"

    engines = [
        EngineHealthItem(
            id="engine-text",
            name="Text Engine",
            status=txt_info.get("status", "degraded"),
            version="v1.0.0",
            latency=format_latency(txt_info.get("latencyMs")),
            type=txt_info.get("type", "heuristic_linguistic_forensics")
        ),
        EngineHealthItem(
            id="engine-image",
            name="Image Engine",
            status=img_info.get("status", "degraded"),
            version="v1.0.0",
            latency=format_latency(img_info.get("latencyMs")),
            type="trained_model (EfficientNetV2-S)" if img_info.get("ready") else "offline"
        ),
        EngineHealthItem(
            id="engine-audio",
            name="Audio Engine",
            status=aud_info.get("status", "degraded"),
            version="v1.0.0",
            latency=format_latency(aud_info.get("latencyMs")),
            type="trained_model (AudioMLP)" if aud_info.get("ready") else "offline"
        ),
        EngineHealthItem(
            id="engine-video",
            name="Video Engine",
            status=vid_info.get("status", "degraded"),
            version="v1.0.0",
            latency=format_latency(vid_info.get("latencyMs")),
            type="spatial_temporal_pipeline" if vid_info.get("ready") else "offline"
        ),
        EngineHealthItem(
            id="engine-fusion",
            name="Fusion Engine",
            status=fus_info.get("status", "operational"),
            version="v1.0.0",
            latency=format_latency(fus_info.get("latencyMs")),
            type="dynamic_weighted_fusion"
        ),
    ]

    engine_details = {
        "text": EngineStatusDetail(status=txt_info.get("status", "degraded"), type=txt_info.get("type", "heuristic_linguistic_forensics")),
        "image": EngineStatusDetail(status=img_info.get("status", "degraded"), type="trained_model (EfficientNetV2-S)" if img_info.get("ready") else "offline"),
        "audio": EngineStatusDetail(status=aud_info.get("status", "degraded"), type="trained_model (AudioMLP)" if aud_info.get("ready") else "offline"),
        "video": EngineStatusDetail(status=vid_info.get("status", "degraded"), type="spatial_temporal_pipeline" if vid_info.get("ready") else "offline"),
        "fusion": EngineStatusDetail(status=fus_info.get("status", "operational"), type="dynamic_weighted_fusion"),
    }

    overall_health = detailed.get("healthScore", 0.0)
    health_text = "Operational" if overall_health >= 80.0 else ("Degraded" if overall_health >= 40.0 else "Unhealthy")

    # Compute real metrics from SQLite database
    now_utc = datetime.now(timezone.utc)
    today_start = datetime(now_utc.year, now_utc.month, now_utc.day, tzinfo=timezone.utc)
    
    total_today = db.query(PredictionHistory).filter(PredictionHistory.created_at >= today_start).count()
    total_all = db.query(PredictionHistory).count()
    
    if total_all > 0:
        manipulated_count = db.query(PredictionHistory).filter(
            PredictionHistory.verdict.in_(["Likely Manipulated", "Likely AI-Generated"])
        ).count()
        ai_rate = round((manipulated_count / total_all) * 100, 1)
    else:
        ai_rate = 0.0

    return SystemOverviewData(
        overallHealthScore=overall_health,
        healthStatusText=health_text,
        engines=engines,
        engineDetails=engine_details,
        totalScansToday=total_today,
        aiDetectionRate=ai_rate
    )

