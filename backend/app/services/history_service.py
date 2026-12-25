import json
from typing import List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.db_models import PredictionHistory
from app.models.schemas import RecentAnalysisItem

def normalize_two_class_verdict(verdict: str, score: float = 50.0) -> str:
    v = (verdict or "").strip()
    if v in ["AI-GENERATED", "REAL / AUTHENTIC"]:
        return v
    v_lower = v.lower()
    if "authentic" in v_lower or "real" in v_lower or "human" in v_lower:
        return "REAL / AUTHENTIC"
    if "ai" in v_lower or "manipulated" in v_lower or "fake" in v_lower:
        return "AI-GENERATED"
    return "AI-GENERATED" if score >= 50.0 else "REAL / AUTHENTIC"

def get_history_items(
    db: Session,
    user_id: str,
    limit: int = 50,
    offset: int = 0,
    type_filter: Optional[str] = None
) -> List[RecentAnalysisItem]:
    query = db.query(PredictionHistory).filter(PredictionHistory.user_id == user_id)
    if type_filter and type_filter.lower() != "all":
        query = query.filter(PredictionHistory.type.ilike(f"%{type_filter}%"))
        
    records = query.order_by(PredictionHistory.created_at.desc()).offset(offset).limit(limit).all()
    
    items = []
    for r in records:
        ts_str = r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        norm_verdict = normalize_two_class_verdict(r.verdict, r.confidence_score)
        
        indicators = []
        if r.indicators_json:
            try:
                indicators = json.loads(r.indicators_json)
            except Exception:
                indicators = []
        if not indicators:
            indicators = [f"Verdict: {norm_verdict}", f"Score: {r.confidence_score}%"]

        items.append(
            RecentAnalysisItem(
                id=r.id,
                analysisId=r.analysis_id,
                fileName=r.filename,
                type=r.type.capitalize(),
                result=norm_verdict,
                score=r.confidence_score,
                timeAgo="Recent",
                timestamp=ts_str,
                size=r.file_size_formatted or "N/A",
                indicators=indicators,
                fileHash=r.file_hash
            )
        )
    return items

def get_history_by_id(db: Session, history_id: str, user_id: str) -> Optional[PredictionHistory]:
    return db.query(PredictionHistory).filter(
        ((PredictionHistory.id == history_id) | (PredictionHistory.analysis_id == history_id)),
        PredictionHistory.user_id == user_id
    ).first()

def delete_history_by_id(db: Session, history_id: str, user_id: str) -> bool:
    item = get_history_by_id(db, history_id, user_id)
    if item:
        db.delete(item)
        db.commit()
        return True
    return False
