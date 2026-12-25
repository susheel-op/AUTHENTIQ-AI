from typing import Dict, Optional, Tuple
from app.config import settings
from app.models.schemas import DetectionVerdict, ModalityBreakdown

class FusionEngine:
    def __init__(self):
        self.base_weights = {
            "text": settings.TEXT_WEIGHT,
            "image": settings.IMAGE_WEIGHT,
            "audio": settings.AUDIO_WEIGHT,
            "video": settings.VIDEO_WEIGHT,
        }

    def resolve_verdict(
        self,
        score: float,
        threshold: float = 75.0,
        is_manipulated_type: bool = False
    ) -> DetectionVerdict:
        """
        score: 0-100 AI-generated / anomaly probability percentage.
        Decision boundary is 50.0%.
        Strict two-class classification:
        - score >= 50.0: 'AI-GENERATED'
        - score < 50.0:  'REAL / AUTHENTIC'
        """
        if score >= 50.0:
            return 'AI-GENERATED'
        return 'REAL / AUTHENTIC'

    def fuse_scores(
        self,
        active_scores: Dict[str, float],
        threshold: float = 75.0
    ) -> Tuple[float, ModalityBreakdown, DetectionVerdict]:
        """
        active_scores: dict like {"text": 91.0, "image": 83.0} where values are 0-100 anomaly probabilities.
        Normalizes weights across only the active modalities.
        """
        if not active_scores:
            return 50.0, ModalityBreakdown(), 'REAL / AUTHENTIC'

        # Filter base weights for active keys
        active_weights = {k: self.base_weights.get(k, 0.25) for k in active_scores.keys()}
        weight_sum = sum(active_weights.values())
        
        if weight_sum <= 0:
            norm_weights = {k: 1.0 / len(active_scores) for k in active_scores.keys()}
        else:
            norm_weights = {k: w / weight_sum for k, w in active_weights.items()}

        fused_score = sum(active_scores[k] * norm_weights[k] for k in active_scores.keys())
        fused_score = max(0.0, min(100.0, fused_score))

        breakdown = ModalityBreakdown(
            text=round(active_scores["text"], 1) if "text" in active_scores else None,
            image=round(active_scores["image"], 1) if "image" in active_scores else None,
            audio=round(active_scores["audio"], 1) if "audio" in active_scores else None,
            video=round(active_scores["video"], 1) if "video" in active_scores else None,
        )

        has_image_or_video = "image" in active_scores or "video" in active_scores
        verdict = self.resolve_verdict(fused_score, threshold=threshold, is_manipulated_type=has_image_or_video)

        return round(fused_score, 1), breakdown, verdict

fusion_engine = FusionEngine()
