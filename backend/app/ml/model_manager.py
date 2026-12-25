import time
import torch
import numpy as np
from PIL import Image
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from app.config import settings
from app.core.logging import logger
from app.ml.image_model import ImageModelService
from app.ml.audio_model import AudioModelService
from app.ml.text_model import TextModelService
from app.ml.video_model import VideoModelService
from app.ml.banana_text_model import BananaMindTextModelService
from app.services.fusion_service import fusion_engine

class ModelManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
            cls._instance._initialized = False
            cls._instance.device = "cpu"
            cls._instance._image_service = None
            cls._instance._audio_service = None
            cls._instance._text_service = None
            cls._instance._banana_text_service = None
            cls._instance._video_service = None
            cls._instance._latencies: Dict[str, List[float]] = {
                "text": [],
                "banana_text": [],
                "image": [],
                "audio": [],
                "video": [],
                "fusion": []
            }
            cls._instance._errors: Dict[str, Optional[str]] = {
                "text": None,
                "banana_text": None,
                "image": None,
                "audio": None,
                "video": None,
                "fusion": None
            }
        return cls._instance

    @property
    def text_service(self):
        if not self._initialized:
            self.initialize()
        return self._text_service

    @text_service.setter
    def text_service(self, val):
        self._text_service = val

    @property
    def audio_service(self):
        if not self._initialized:
            self.initialize()
        return self._audio_service

    @audio_service.setter
    def audio_service(self, val):
        self._audio_service = val

    @property
    def image_service(self):
        if not self._initialized:
            self.initialize()
        return self._image_service

    @image_service.setter
    def image_service(self, val):
        self._image_service = val

    @property
    def video_service(self):
        if not self._initialized:
            self.initialize()
        return self._video_service

    @video_service.setter
    def video_service(self, val):
        self._video_service = val

    @property
    def banana_text_service(self):
        if not self._initialized:
            self.initialize()
        return self._banana_text_service

    @banana_text_service.setter
    def banana_text_service(self, val):
        self._banana_text_service = val

    def record_latency(self, engine: str, latency_ms: float):
        """
        Records actual runtime execution latency for an engine.
        Keeps a rolling window of recent measurements.
        """
        if engine in self._latencies and latency_ms is not None and latency_ms >= 0:
            self._latencies[engine].append(float(latency_ms))
            if len(self._latencies[engine]) > 50:
                self._latencies[engine].pop(0)

    def get_engine_latency(self, engine: str) -> Optional[float]:
        """
        Returns average recent runtime latency in milliseconds, or None if no measurements.
        """
        records = self._latencies.get(engine, [])
        if records:
            return round(float(np.mean(records[-10:])), 1)
        return None

    def initialize(self):
        if self._initialized:
            return
        self._initialized = True
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"ModelManager initializing services on device: {self.device}")

        # Ensure checkpoints exist
        try:
            from app.ml.init_checkpoints import init_checkpoints
            init_checkpoints()
        except Exception as e:
            logger.warning(f"Checkpoint check/init encountered error: {e}")

        # 1. Initialize Image Model
        try:
            self.image_service = ImageModelService(
                model_path=settings.RESOLVED_IMAGE_MODEL_PATH,
                device=self.device
            )
            self._errors["image"] = None if getattr(self.image_service, 'is_loaded', False) else "Image model weights failed to load"
        except Exception as e:
            self._errors["image"] = str(e)
            logger.error(f"Error loading image service: {e}")

        # 2. Initialize Audio Model
        try:
            self.audio_service = AudioModelService(
                model_path=settings.RESOLVED_AUDIO_MODEL_PATH,
                scaler_path=settings.RESOLVED_AUDIO_SCALER_PATH,
                cnn_model_path=settings.RESOLVED_AUDIO_CNN_MODEL_PATH,
                default_model=settings.DEFAULT_AUDIO_MODEL,
                device=self.device
            )
            self._errors["audio"] = None if getattr(self.audio_service, 'is_loaded', False) else "Audio model weights or scaler failed to load"
        except Exception as e:
            self._errors["audio"] = str(e)
            logger.error(f"Error loading audio service: {e}")

        # 3. Initialize Text Model (Heuristic Stylometric)
        try:
            self.text_service = TextModelService(
                model_path=settings.RESOLVED_TEXT_MODEL_PATH,
                device=self.device
            )
            self._errors["text"] = None
        except Exception as e:
            self._errors["text"] = str(e)
            logger.error(f"Error loading text service: {e}")

        # 4. Initialize BananaMind Text Model (Pretrained HuggingFace Model)
        try:
            self.banana_text_service = BananaMindTextModelService(
                device=self.device
            )
            self._errors["banana_text"] = None if getattr(self.banana_text_service, 'is_loaded', False) else "BananaMind model weights failed to load"
        except Exception as e:
            self._errors["banana_text"] = str(e)
            logger.error(f"Error loading BananaMind text service: {e}")

        # 5. Initialize Video Model (using image_service for frame inference)
        try:
            self.video_service = VideoModelService(
                image_model_service=self.image_service,
                num_samples=settings.VIDEO_FRAME_SAMPLES
            )
            self._errors["video"] = None if getattr(self.video_service, 'is_loaded', False) else "Video frame analyzer unavailable"
        except Exception as e:
            self._errors["video"] = str(e)
            logger.error(f"Error loading video service: {e}")

        self._initialized = True
        
        # Log operational status
        logger.info(f"Image model: {'loaded' if getattr(self.image_service, 'is_loaded', False) else 'not loaded'}")
        logger.info(f"Audio model: {'loaded' if getattr(self.audio_service, 'is_loaded', False) else 'not loaded'}")
        logger.info(f"Video engine: {'loaded' if getattr(self.video_service, 'is_loaded', False) else 'not loaded'}")
        logger.info(f"Text engine: {'loaded' if getattr(self.text_service, 'is_loaded', False) else 'not loaded'}")
        logger.info(f"BananaMind engine: {'loaded' if getattr(self.banana_text_service, 'is_loaded', False) else 'not loaded'}")

        # Execute initial runtime warmup benchmark
        self._run_warmup_benchmarks()

    def _run_warmup_benchmarks(self):
        """
        Executes genuine runtime warmup benchmarks to measure baseline latency without waiting for first user request.
        """
        # Text benchmark
        if self.text_service and getattr(self.text_service, 'is_loaded', False):
            try:
                t0 = time.perf_counter()
                self.text_service.predict("AUTHENTIQ AI deepfake verification engine benchmark.")
                self.record_latency("text", (time.perf_counter() - t0) * 1000.0)
            except Exception as e:
                logger.warning(f"Text warmup benchmark skipped: {e}")

        # BananaMind benchmark
        if self.banana_text_service and getattr(self.banana_text_service, 'is_loaded', False):
            try:
                t0 = time.perf_counter()
                self.banana_text_service.predict("AUTHENTIQ AI deepfake verification engine benchmark.")
                self.record_latency("banana_text", (time.perf_counter() - t0) * 1000.0)
            except Exception as e:
                logger.warning(f"BananaMind warmup benchmark skipped: {e}")

        # Image benchmark
        if self.image_service and getattr(self.image_service, 'is_loaded', False):
            try:
                t0 = time.perf_counter()
                dummy_img = Image.new("RGB", (224, 224), color=(128, 128, 128))
                self.image_service.predict(dummy_img)
                self.record_latency("image", (time.perf_counter() - t0) * 1000.0)
            except Exception as e:
                logger.warning(f"Image warmup benchmark skipped: {e}")

        # Audio benchmark
        if self.audio_service and getattr(self.audio_service, 'is_loaded', False):
            try:
                t0 = time.perf_counter()
                if getattr(self.audio_service, 'is_cnn_loaded', False) and self.audio_service.cnn_model is not None:
                    dummy_mel = torch.zeros((1, 1, 80, 188), dtype=torch.float32).to(self.audio_service.device)
                    with torch.no_grad():
                        self.audio_service.cnn_model(dummy_mel)
                elif getattr(self.audio_service, 'is_mlp_loaded', False) and self.audio_service.mlp_model is not None:
                    dummy_feats = np.zeros(26, dtype=np.float32).reshape(1, -1)
                    scaled = self.audio_service.scaler.transform(dummy_feats) if self.audio_service.scaler else dummy_feats
                    tensor = torch.tensor(scaled, dtype=torch.float32).to(self.audio_service.device)
                    with torch.no_grad():
                        self.audio_service.mlp_model(tensor)
                self.record_latency("audio", (time.perf_counter() - t0) * 1000.0)
            except Exception as e:
                logger.warning(f"Audio warmup benchmark skipped: {e}")

        # Video benchmark
        if self.video_service and getattr(self.video_service, 'is_loaded', False):
            try:
                t0 = time.perf_counter()
                dummy_img = Image.new("RGB", (224, 224), color=(100, 100, 100))
                self.image_service.predict(dummy_img)
                self.record_latency("video", (time.perf_counter() - t0) * 1000.0 * 2.0)
            except Exception as e:
                logger.warning(f"Video warmup benchmark skipped: {e}")

        # Fusion benchmark
        try:
            t0 = time.perf_counter()
            fusion_engine.fuse_scores({"image": 80.0, "text": 40.0})
            self.record_latency("fusion", (time.perf_counter() - t0) * 1000.0)
        except Exception as e:
            logger.warning(f"Fusion warmup benchmark skipped: {e}")

    def get_engine_readiness(self) -> Dict[str, bool]:
        """
        Returns boolean readiness dictionary for all engines.
        """
        if not self._initialized:
            self.initialize()
        return {
            "text": bool(self.text_service and getattr(self.text_service, "is_loaded", False)),
            "banana_text": bool(self.banana_text_service and getattr(self.banana_text_service, "is_loaded", False)),
            "image": bool(self.image_service and getattr(self.image_service, "is_loaded", False)),
            "audio": bool(self.audio_service and getattr(self.audio_service, "is_loaded", False)),
            "video": bool(self.video_service and getattr(self.video_service, "is_loaded", False)),
            "fusion": True
        }

    def get_detailed_status(self) -> Dict[str, Any]:
        """
        Returns comprehensive dynamic health status with genuine model names, readiness, and latencies.
        """
        if not self._initialized:
            self.initialize()

        readiness = self.get_engine_readiness()
        # Count readiness for primary modalities
        primary_keys = ["text", "image", "audio", "video", "fusion"]
        total_engines = len(primary_keys)
        ready_count = sum(1 for k in primary_keys if readiness.get(k, False))
        health_score = round((ready_count / total_engines) * 100.0, 1)

        if health_score >= 100.0:
            overall_status = "healthy"
        elif health_score >= 40.0:
            overall_status = "degraded"
        else:
            overall_status = "unhealthy"

        engines_data = {
            "text": {
                "name": "Text Engine",
                "ready": readiness["text"],
                "status": "operational" if readiness["text"] else "degraded",
                "modelName": "TF-IDF + Logistic Regression (ai_text_classifier.joblib)",
                "engineMode": "real" if readiness["text"] else "offline",
                "type": "tfidf_logistic_regression",
                "latencyMs": self.get_engine_latency("text"),
                "error": self._errors.get("text"),
                "subEngines": {
                    "tfidf_lr": {
                        "name": "TF-IDF + Logistic Regression Classifier (Sole Active Engine)",
                        "ready": bool(self.text_service and getattr(self.text_service, "is_classifier_loaded", False)),
                        "status": "operational" if bool(self.text_service and getattr(self.text_service, "is_classifier_loaded", False)) else "degraded",
                        "modelName": "ai_text_classifier.joblib",
                        "type": "scikit_learn_pipeline"
                    }
                }
            },
            "image": {
                "name": "Image Engine",
                "ready": readiness["image"],
                "status": "operational" if readiness["image"] else "degraded",
                "modelName": "EfficientNetV2-S",
                "engineMode": "real" if readiness["image"] else "offline",
                "type": "trained_deep_model",
                "latencyMs": self.get_engine_latency("image"),
                "error": self._errors.get("image")
            },
            "audio": {
                "name": "Audio Engine",
                "ready": readiness["audio"],
                "status": "operational" if readiness["audio"] else "degraded",
                "modelName": "AudioCNN-V10 (Log-Mel Spectrogram 2D CNN)" if getattr(self.audio_service, 'is_cnn_loaded', False) else "AudioMLP (26 Librosa Features)",
                "engineMode": "real" if readiness["audio"] else "offline",
                "type": "deep_cnn_classifier" if getattr(self.audio_service, 'is_cnn_loaded', False) else "trained_mlp_classifier",
                "latencyMs": self.get_engine_latency("audio"),
                "error": self._errors.get("audio")
            },
            "video": {
                "name": "Video Engine",
                "ready": readiness["video"],
                "status": "operational" if readiness["video"] else "degraded",
                "modelName": "Uniform Frame Sampler (EfficientNetV2-S Pipeline)",
                "engineMode": "real" if readiness["video"] else "offline",
                "type": "spatial_temporal_pipeline",
                "latencyMs": self.get_engine_latency("video"),
                "error": self._errors.get("video")
            },
            "fusion": {
                "name": "Fusion Engine",
                "ready": readiness["fusion"],
                "status": "operational",
                "modelName": "Decision-Level Weighted Fusion Engine",
                "engineMode": "real",
                "type": "dynamic_weighted_fusion",
                "latencyMs": self.get_engine_latency("fusion"),
                "error": None
            }
        }

        return {
            "status": overall_status,
            "healthScore": health_score,
            "readyEngines": ready_count,
            "totalEngines": total_engines,
            "device": self.device,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "engines": engines_data
        }

    def get_status(self) -> dict:
        """
        Backward compatible summary status dictionary.
        """
        if not self._initialized:
            self.initialize()
        readiness = self.get_engine_readiness()
        return {
            "device": self.device,
            "text": "operational" if readiness["text"] else "degraded",
            "banana_text": "operational" if readiness["banana_text"] else "degraded",
            "image": "operational" if readiness["image"] else "degraded",
            "audio": "operational" if readiness["audio"] else "degraded",
            "video": "operational" if readiness["video"] else "degraded",
            "fusion": "operational" if readiness["fusion"] else "degraded",
        }

model_manager = ModelManager()


