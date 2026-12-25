import cv2
import numpy as np
from PIL import Image
from app.core.logging import logger
from app.ml.image_model import ImageModelService

class VideoModelService:
    def __init__(self, image_model_service: ImageModelService, num_samples: int = 16):
        self.image_service = image_model_service
        self.num_samples = num_samples
        logger.info(f"Video frame sampling forensic service initialized (samples={num_samples})")

    @property
    def is_loaded(self) -> bool:
        return bool(self.image_service and self.image_service.is_loaded)

    def predict(self, video_path: str) -> dict:
        """
        Samples N representative frames across video, evaluates frame deepfake probability
        using EfficientNetV2-S, and measures temporal prediction drift.
        
        Forensic Definition:
        - Temporal Prediction Drift: Inter-frame standard deviation of frame-level model predictions.
          In natural unmanipulated videos, facial features remain temporally consistent across frames.
          In frame-spliced or face-swapped deepfakes, temporal flickering / jitter causes prediction drift.
          
        Limitations:
        - This metric evaluates inter-frame model prediction variance across sampled frames;
          it is NOT a 3D spatiotemporal neural network (e.g. 3D CNN or Video Transformer).
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        duration = total_frames / fps if total_frames > 0 else 0

        if total_frames <= 0:
            cap.release()
            raise ValueError("Video contains no readable frames.")

        # Uniform frame sampling indices
        indices = np.linspace(0, total_frames - 1, num=min(self.num_samples, total_frames), dtype=int)
        
        frame_scores = []
        for idx in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if not ret or frame is None:
                continue
            
            # Convert BGR (OpenCV) to RGB (PIL)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            
            if self.image_service and self.image_service.is_loaded:
                prob = self.image_service.predict(pil_img)
            else:
                # Heuristic frame variance metric if model not present
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
                prob = min(0.9, max(0.1, 1.0 - (lap_var / 500.0)))
                
            frame_scores.append(prob)

        cap.release()

        if not frame_scores:
            return {"fake_prob": 0.5, "temporal_drift": 0.0, "sampled_frames": 0, "duration_sec": round(duration, 2)}

        avg_score = float(np.mean(frame_scores))
        max_score = float(np.max(frame_scores))
        temporal_drift = float(np.std(frame_scores)) if len(frame_scores) > 1 else 0.0
        
        # Weighted combination: 70% mean frame anomaly + 30% peak anomaly
        final_fake_prob = 0.7 * avg_score + 0.3 * max_score

        return {
            "fake_prob": final_fake_prob,
            "temporal_drift": round(temporal_drift * 100, 1),
            "sampled_frames": len(frame_scores),
            "duration_sec": round(duration, 2),
            "frame_scores": [round(s * 100, 1) for s in frame_scores]
        }
