from datetime import datetime, timezone
import json
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.models.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True) # usr-xxxx
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True) # Hashed password (bcrypt)
    google_sub = Column(String, unique=True, index=True, nullable=True)
    name = Column(String, nullable=True)
    profile_picture = Column(String, nullable=True)
    email_verified = Column(Boolean, default=False)
    role = Column(String, default="Analyst")
    plan = Column(String, default="Pro Forensic Plan")
    confidence_threshold = Column(Float, default=75.0)
    zero_retention = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_login = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    analyses = relationship("PredictionHistory", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("ForensicReport", back_populates="user", cascade="all, delete-orphan")

class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(String, primary_key=True, index=True) # scan-xxxx
    analysis_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    type = Column(String, nullable=False) # 'text', 'image', 'audio', 'video', 'multimodal'
    filename = Column(String, nullable=False)
    verdict = Column(String, nullable=False)
    confidence_score = Column(Float, nullable=False)
    
    text_score = Column(Float, nullable=True)
    image_score = Column(Float, nullable=True)
    audio_score = Column(Float, nullable=True)
    video_score = Column(Float, nullable=True)
    
    summary = Column(Text, nullable=False)
    artifacts_json = Column(Text, nullable=True) # JSON string of artifacts list
    indicators_json = Column(Text, nullable=True) # JSON string of indicators list
    
    processing_time = Column(Float, default=0.0)
    engine_mode = Column(String, default="real")
    file_size_formatted = Column(String, default="N/A")
    file_hash = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="analyses")
    report = relationship("ForensicReport", back_populates="analysis", uselist=False, cascade="all, delete-orphan")

class ForensicReport(Base):
    __tablename__ = "forensic_reports"

    id = Column(String, primary_key=True, index=True) # rep-xxxx
    report_number = Column(String, unique=True, index=True, nullable=False) # AUTH-2026-XXXX-X
    user_id = Column(String, ForeignKey("users.id"), index=True, nullable=False)
    analysis_id = Column(String, ForeignKey("prediction_history.analysis_id"), index=True, nullable=True)
    title = Column(String, nullable=False)
    target_file = Column(String, nullable=False)
    type = Column(String, nullable=False)
    verdict = Column(String, nullable=False)
    confidence_score = Column(Float, nullable=False)
    generated_date = Column(String, nullable=False)
    file_hash = Column(String, nullable=False)
    status = Column(String, default="Ready") # 'Ready', 'Archived', 'Draft'
    analyst = Column(String, default="Lead Analyst (Free Plan)")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="reports")
    analysis = relationship("PredictionHistory", back_populates="report")
