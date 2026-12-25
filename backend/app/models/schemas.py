from typing import Literal, Optional, List, Dict
from pydantic import BaseModel, Field, EmailStr

ContentType = Literal['text', 'image', 'audio', 'video', 'multimodal']
DetectionVerdict = Literal[
    'AI-GENERATED',
    'REAL / AUTHENTIC',
    'Likely AI-Generated',
    'Authentic',
    'Uncertain',
    'Likely Manipulated'
]

class ModalityBreakdown(BaseModel):
    text: Optional[float] = None
    image: Optional[float] = None
    audio: Optional[float] = None
    video: Optional[float] = None

class ForensicArtifact(BaseModel):
    name: str
    description: str
    anomalyScore: float

class AnalysisResponsePayload(BaseModel):
    success: bool = True
    analysisId: str
    type: ContentType
    verdict: DetectionVerdict
    confidenceScore: float
    breakdown: Optional[ModalityBreakdown] = None
    summary: str
    artifacts: Optional[List[ForensicArtifact]] = None
    fileHash: Optional[str] = None
    fileSizeFormatted: Optional[str] = None
    processingTime: Optional[float] = 0.0
    processedAt: str
    engineMode: Optional[str] = "real"
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    class_probabilities: Optional[Dict[str, float]] = None
    classProbabilities: Optional[Dict[str, float]] = None
    is_low_confidence: Optional[bool] = False
    warning: Optional[str] = None
    ai_probability: Optional[float] = None
    authentic_probability: Optional[float] = None

class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text content to evaluate")
    model: Optional[str] = "heuristic"

class TextClassifierRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text content to evaluate using TF-IDF + Logistic Regression")
    threshold: Optional[float] = 0.5

class RecentAnalysisItem(BaseModel):
    id: str
    analysisId: Optional[str] = None
    fileName: str
    type: Literal['Text', 'Image', 'Audio', 'Video', 'Multimodal']
    result: DetectionVerdict
    score: float
    timeAgo: str
    timestamp: str
    size: Optional[str] = "N/A"
    indicators: Optional[List[str]] = []
    fileHash: Optional[str] = None

class EngineHealthItem(BaseModel):
    id: str
    name: str
    status: Literal['pending', 'operational', 'degraded']
    version: str
    latency: Optional[str] = "Operational"
    type: Optional[str] = "heuristic"

class EngineStatusDetail(BaseModel):
    status: str
    type: str

class SystemOverviewData(BaseModel):
    overallHealthScore: float
    healthStatusText: str
    engines: List[EngineHealthItem]
    engineDetails: Optional[Dict[str, EngineStatusDetail]] = None
    totalScansToday: int
    aiDetectionRate: float

class ForensicReportItem(BaseModel):
    id: str
    reportNumber: str
    analysisId: Optional[str] = None
    title: str
    targetFile: str
    type: ContentType
    verdict: DetectionVerdict
    confidenceScore: float
    generatedDate: str
    fileHash: str
    status: Literal['Ready', 'Archived', 'Draft'] = "Ready"
    analyst: str
    summary: Optional[str] = None
    artifacts: Optional[List[ForensicArtifact]] = None
    indicators: Optional[List[str]] = None
    breakdown: Optional[ModalityBreakdown] = None
    processingTime: Optional[float] = None

class CreateReportRequest(BaseModel):
    analysis_id: str
    title: Optional[str] = None

class UserRegisterRequest(BaseModel):
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    name: Optional[str] = None

class UserLoginRequest(BaseModel):
    email: str
    password: str

class GoogleAuthRequest(BaseModel):
    credential: Optional[str] = Field(None, description="Google / Firebase ID Token JWT")
    id_token: Optional[str] = Field(None, description="Google / Firebase ID Token JWT")
    access_token: Optional[str] = Field(None, description="Google OAuth2 Access Token")

class UserProfile(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    picture: Optional[str] = None
    role: str = "Analyst"
    plan: str = "Pro Forensic Plan"
    confidenceThreshold: float = 75.0
    zeroRetention: bool = True
    google_sub: Optional[str] = None

class UserAuthResponse(BaseModel):
    success: bool = True
    token: str
    access_token: Optional[str] = None
    token_type: Optional[str] = "bearer"
    user: UserProfile

class UserSettingsResponse(BaseModel):
    confidenceThreshold: float
    zeroRetention: bool
    email: str
    name: Optional[str] = None

class UserSettingsUpdateRequest(BaseModel):
    confidenceThreshold: Optional[float] = Field(None, ge=50, le=99)
    zeroRetention: Optional[bool] = None
    name: Optional[str] = None
