import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base directory references
BACKEND_DIR = Path(__file__).resolve().parent.parent
# Candidate project roots
POSSIBLE_ROOTS = [
    BACKEND_DIR.parent, # c:\...\AUTHENTIQ-AI
    BACKEND_DIR,        # c:\...\backend
    BACKEND_DIR.parent.parent # if deeper
]

def find_models_dir() -> Path:
    """Locates the models directory by checking possible parent hierarchy."""
    for root in POSSIBLE_ROOTS:
        models_cand = root / "models"
        if models_cand.exists() and models_cand.is_dir():
            return models_cand
    return BACKEND_DIR.parent / "models"

MODELS_DIR = find_models_dir()
PROJECT_ROOT = MODELS_DIR.parent

def resolve_model_path(path_str: str) -> str:
    """Resolves a model path to an absolute path across any working directory."""
    if not path_str:
        return ""
    p = Path(path_str)
    if p.is_absolute() and p.exists():
        return str(p)
    
    # Try relative to MODELS_DIR
    if (MODELS_DIR / p).exists():
        return str(MODELS_DIR / p)
    
    # Try if path_str already includes 'models/'
    p_parts = p.parts
    if p_parts and p_parts[0] == "models":
        rel_sub = Path(*p_parts[1:])
        if (MODELS_DIR / rel_sub).exists():
            return str(MODELS_DIR / rel_sub)

    # Check candidates
    for root in [PROJECT_ROOT, BACKEND_DIR, BACKEND_DIR.parent]:
        cand = root / p
        if cand.exists():
            return str(cand)
            
    return str(PROJECT_ROOT / p)

class Settings(BaseSettings):
    APP_NAME: str = "AUTHENTIQ AI Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    API_PREFIX: str = "/api/v1"
    FRONTEND_URL: str = "http://localhost:5173"
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:5173", "http://localhost:3000", "http://localhost:3001", "http://localhost:3002",
        "http://127.0.0.1:5173", "http://127.0.0.1:3000", "http://127.0.0.1:3001", "http://127.0.0.1:3002"
    ]
    
    DATABASE_URL: str = f"sqlite:///{BACKEND_DIR / 'database.db'}"
    
    MAX_FILE_SIZE_MB: int = 100
    
    DEMO_MODE: bool = False
    
    TEXT_MODEL_PATH: str = "models/text/ai_text_classifier.joblib"
    DEFAULT_TEXT_MODEL: str = "tfidf_lr"
    IMAGE_MODEL_PATH: str = "models/image/image_efficientnetv2s_best.pt"
    AUDIO_MODEL_PATH: str = "models/audio/audio_mlp_best.pt"
    AUDIO_SCALER_PATH: str = "models/audio/preprocessor/scaler.pkl"
    AUDIO_CNN_MODEL_PATH: str = "models/audio/v10/audio_deepfake_model_v10_cnn.pt"
    DEFAULT_AUDIO_MODEL: str = "cnn_v10"
    VIDEO_MODEL_PATH: str = ""
    
    TEXT_WEIGHT: float = 0.20
    IMAGE_WEIGHT: float = 0.25
    AUDIO_WEIGHT: float = 0.20
    VIDEO_WEIGHT: float = 0.35
    
    DEFAULT_CONFIDENCE_THRESHOLD: float = 75.0
    VIDEO_FRAME_SAMPLES: int = 16

    # Google OAuth 2.0 Settings
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/google/callback"
    
    # Firebase Settings
    FIREBASE_PROJECT_ID: str = "multimodal-fake-detectio-38518"
    FIREBASE_API_KEY: str = ""
    
    # Environment Mode
    ENVIRONMENT: str = "development"

    # JWT Session Settings (Loaded from environment / .env file only)
    JWT_SECRET: str = ""
    JWT_EXPIRE_MINUTES: int = 1440 # 24 hours

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def RESOLVED_JWT_SECRET(self) -> str:
        """
        Retrieves JWT secret from environment.
        Fails safely in non-development environment if secret is not set.
        """
        secret = self.JWT_SECRET or os.getenv("JWT_SECRET", "")
        if not secret:
            if self.ENVIRONMENT.lower() in ["production", "prod", "staging"]:
                raise ValueError("CRITICAL SECURITY ERROR: JWT_SECRET environment variable is required in production.")
            return "authq_local_dev_secret_ephemeral_key"
        return secret

    @property
    def UPLOAD_DIR(self) -> Path:
        dir_path = BACKEND_DIR / "uploads"
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path

    @property
    def RESOLVED_IMAGE_MODEL_PATH(self) -> str:
        return resolve_model_path(self.IMAGE_MODEL_PATH)

    @property
    def RESOLVED_AUDIO_MODEL_PATH(self) -> str:
        return resolve_model_path(self.AUDIO_MODEL_PATH)

    @property
    def RESOLVED_AUDIO_SCALER_PATH(self) -> str:
        return resolve_model_path(self.AUDIO_SCALER_PATH)

    @property
    def RESOLVED_AUDIO_CNN_MODEL_PATH(self) -> str:
        return resolve_model_path(self.AUDIO_CNN_MODEL_PATH)

    @property
    def RESOLVED_VIDEO_MODEL_PATH(self) -> str:
        return resolve_model_path(self.VIDEO_MODEL_PATH)

    @property
    def RESOLVED_TEXT_MODEL_PATH(self) -> str:
        return resolve_model_path(self.TEXT_MODEL_PATH or "models/text/ai_text_classifier.joblib")

settings = Settings()
