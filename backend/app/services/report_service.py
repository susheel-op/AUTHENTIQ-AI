import json
import uuid
from typing import List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.db_models import ForensicReport, PredictionHistory, User
from app.models.schemas import ForensicReportItem, ForensicArtifact, ModalityBreakdown
from app.services.history_service import normalize_two_class_verdict

def _format_report_item(r: ForensicReport, analysis: Optional[PredictionHistory] = None) -> ForensicReportItem:
    artifacts_list: Optional[List[ForensicArtifact]] = None
    indicators_list: Optional[List[str]] = None
    breakdown_obj: Optional[ModalityBreakdown] = None
    summary_text: Optional[str] = None
    proc_time: Optional[float] = None

    if analysis:
        summary_text = analysis.summary
        proc_time = analysis.processing_time
        
        # Parse genuine artifacts
        if analysis.artifacts_json:
            try:
                raw_arts = json.loads(analysis.artifacts_json)
                if isinstance(raw_arts, list):
                    artifacts_list = []
                    for art in raw_arts:
                        if isinstance(art, dict):
                            artifacts_list.append(ForensicArtifact(
                                name=art.get("name", "Forensic Indicator"),
                                description=art.get("description", ""),
                                anomalyScore=float(art.get("anomalyScore", art.get("score", 0.0)))
                            ))
            except Exception:
                artifacts_list = None

        # Parse genuine indicators
        if analysis.indicators_json:
            try:
                raw_inds = json.loads(analysis.indicators_json)
                if isinstance(raw_inds, list):
                    indicators_list = [str(i) for i in raw_inds]
            except Exception:
                indicators_list = None

        # Format modality breakdown
        if any(score is not None for score in [analysis.text_score, analysis.image_score, analysis.audio_score, analysis.video_score]):
            breakdown_obj = ModalityBreakdown(
                text=analysis.text_score,
                image=analysis.image_score,
                audio=analysis.audio_score,
                video=analysis.video_score
            )

    norm_verdict = normalize_two_class_verdict(r.verdict, r.confidence_score)

    return ForensicReportItem(
        id=r.id,
        reportNumber=r.report_number,
        analysisId=r.analysis_id,
        title=r.title,
        targetFile=r.target_file,
        type=r.type,
        verdict=norm_verdict,
        confidenceScore=r.confidence_score,
        generatedDate=r.generated_date,
        fileHash=r.file_hash if r.file_hash else (analysis.file_hash if analysis and analysis.file_hash else "Unavailable"),
        status=r.status,
        analyst=r.analyst,
        summary=summary_text,
        artifacts=artifacts_list,
        indicators=indicators_list,
        breakdown=breakdown_obj,
        processingTime=proc_time
    )

def get_reports_list(db: Session, user_id: str) -> List[ForensicReportItem]:
    reports = db.query(ForensicReport).filter(
        ForensicReport.user_id == user_id
    ).order_by(ForensicReport.created_at.desc()).all()
    
    items = []
    for r in reports:
        # Load linked genuine analysis record
        analysis = None
        if r.analysis_id:
            analysis = db.query(PredictionHistory).filter(
                PredictionHistory.analysis_id == r.analysis_id,
                PredictionHistory.user_id == user_id
            ).first()
        items.append(_format_report_item(r, analysis))
    return items

def get_report_by_id(db: Session, report_id: str, user_id: str) -> Optional[ForensicReportItem]:
    r = db.query(ForensicReport).filter(
        ((ForensicReport.id == report_id) | (ForensicReport.report_number == report_id)),
        ForensicReport.user_id == user_id
    ).first()
    if not r:
        return None
    
    analysis = None
    if r.analysis_id:
        analysis = db.query(PredictionHistory).filter(
            PredictionHistory.analysis_id == r.analysis_id,
            PredictionHistory.user_id == user_id
        ).first()
    return _format_report_item(r, analysis)

def create_report_from_analysis(
    db: Session,
    user_id: str,
    analysis_id: str,
    title: Optional[str] = None
) -> ForensicReportItem:
    # 1. Fetch genuine analysis record
    analysis = db.query(PredictionHistory).filter(
        ((PredictionHistory.analysis_id == analysis_id) | (PredictionHistory.id == analysis_id)),
        PredictionHistory.user_id == user_id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "ANALYSIS_NOT_FOUND", "message": f"Analysis record '{analysis_id}' not found for current user."}
        )

    # Check if report already exists for this analysis
    existing = db.query(ForensicReport).filter(
        ForensicReport.analysis_id == analysis.analysis_id,
        ForensicReport.user_id == user_id
    ).first()
    if existing:
        return get_report_by_id(db, existing.id, user_id)

    # 2. Fetch user to format analyst field
    user = db.query(User).filter(User.id == user_id).first()
    analyst_name = f"{user.name or 'Forensic Analyst'} ({user.plan or 'Pro Plan'})" if user else "Lead Analyst"

    report_id = f"rep-{uuid.uuid4().hex[:8]}"
    rep_num = f"AUTH-2026-{uuid.uuid4().hex[:4].upper()}-A"
    rep_title = title or f"{analysis.type.capitalize()} Forensics Certificate — {analysis.filename}"
    gen_date = datetime.now(timezone.utc).strftime("%b %d, %Y")

    # Cryptographic SHA-256 integrity: use actual file_hash from analysis; never generate a fake hash.
    actual_file_hash = analysis.file_hash if analysis.file_hash else "Unavailable"

    new_report = ForensicReport(
        id=report_id,
        report_number=rep_num,
        user_id=user_id,
        analysis_id=analysis.analysis_id,
        title=rep_title,
        target_file=analysis.filename,
        type=analysis.type.lower(),
        verdict=analysis.verdict,
        confidence_score=analysis.confidence_score,
        generated_date=gen_date,
        file_hash=actual_file_hash,
        status="Ready",
        analyst=analyst_name,
        created_at=datetime.now(timezone.utc)
    )
    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    return get_report_by_id(db, new_report.id, user_id)
