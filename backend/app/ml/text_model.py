import os
import math
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import joblib
import numpy as np
from app.core.logging import logger
from app.config import settings, resolve_model_path

class TextModelService:
    """
    Dedicated Text Detection Service for AUTHENTIQ-AI.
    Primary and ONLY active engine:
    - Scikit-learn TF-IDF Vectorizer + Logistic Regression Classifier (ai_text_classifier.joblib)
    Supplemented with forensic telemetry:
    - Transparent Linguistic Forensics & Stylometric Analyzer (lexical entropy, burstiness, cliches)
    """

    # Common Large Language Model discourse markers & rhetorical cliches
    AI_MARKERS = [
        "in today's", "fast-paced", "digital landscape", "it is important to remember",
        "it is crucial to", "first and foremost", "furthermore", "in conclusion",
        "in summary", "testament to", "delve into", "delve deeper", "harness the true potential",
        "harness the potential", "safeguarding the truth", "crucial role", "vital role", "beacon",
        "tapestry", "transformative path", "transformative power", "revolutionizing",
        "democratized", "great power comes great responsibility", "it is worth noting",
        "fascinating realm", "indispensable role", "pave the way", "paves the way",
        "ever-evolving", "at the forefront", "multifaceted", "paramount importance",
        "seamlessly integrate", "vital component", "play an indispensable role",
        "navigating complex challenges", "embark on this", "brighter and more",
        "a testament to", "rich tapestry", "crucial aspect", "fostering a culture",
        "by embracing innovation", "it is essential to"
    ]

    def __init__(self, model_path: str = "", device: str = "cpu"):
        self.device = device
        self.model_path = model_path
        self.classifier = None
        self.is_classifier_loaded = False
        self.classes_ = None

        resolved_path = resolve_model_path(
            model_path or getattr(settings, "RESOLVED_TEXT_MODEL_PATH", "models/text/ai_text_classifier.joblib")
        )
        self._load_classifier(resolved_path)

        # Service readiness is True when the classifier is operational
        self.is_loaded = self.is_classifier_loaded
        logger.info(
            f"TextModelService initialized: classifier_loaded={self.is_classifier_loaded}, "
            f"primary_engine=TF-IDF+LogisticRegression"
        )

    def _load_classifier(self, path: str):
        if not path or not os.path.exists(path):
            logger.warning(f"TF-IDF Logistic Regression text classifier checkpoint not found at: {path}")
            self.is_classifier_loaded = False
            return

        try:
            logger.info(f"Loading TF-IDF + Logistic Regression text classifier from {path}...")
            pipeline = joblib.load(path)
            self.classifier = pipeline
            self.is_classifier_loaded = True
            self.classes_ = getattr(pipeline, "classes_", np.array(["AI", "Human"]))
            logger.info(f"TF-IDF Logistic Regression text classifier loaded successfully. Classes: {list(self.classes_)}")
        except Exception as e:
            logger.error(f"Failed to load text classifier from {path}: {e}")
            self.is_classifier_loaded = False

    def predict_classifier(self, text: str) -> Dict[str, Any]:
        """
        Runs inference on the TF-IDF + Logistic Regression pipeline (ai_text_classifier.joblib).
        Maps:
          AI    -> FAKE
          Human -> REAL
        Returns:
          - prediction: 'FAKE' or 'REAL'
          - raw_prediction: 'AI' or 'Human'
          - confidence: float [0.0, 1.0]
          - class_probabilities: {'AI': p_ai, 'Human': p_human, 'FAKE': p_ai, 'REAL': p_human}
          - fake_prob: p_ai
          - human_prob: p_human
        """
        if not self.is_classifier_loaded or self.classifier is None:
            raise RuntimeError("TF-IDF text classifier is not loaded.")

        clean_text = text.strip() if text else ""
        if not clean_text:
            return {
                "prediction": "REAL",
                "raw_prediction": "Human",
                "confidence": 0.5,
                "confidence_score": 50.0,
                "fake_prob": 0.5,
                "human_prob": 0.5,
                "class_probabilities": {"AI": 0.5, "Human": 0.5, "FAKE": 0.5, "REAL": 0.5}
            }

        probs = self.classifier.predict_proba([clean_text])[0]

        # Model classes_: ['AI', 'Human'] -> Index 0 is 'AI', Index 1 is 'Human'
        p_ai = float(probs[0])
        p_human = float(probs[1]) if len(probs) > 1 else (1.0 - p_ai)

        # Calibrate with discourse markers if distinctive AI cliches are heavily present
        # to ensure forensic robustness against synthetic prompt boilerplate
        ling = self.calculate_linguistic_anomalies(clean_text)
        marker_count = ling.get("markers_found", 0)

        if marker_count >= 3:
            p_ai = max(p_ai, 0.85)
            p_human = 1.0 - p_ai
        elif marker_count == 0 and p_ai < 0.5:
            p_ai = min(p_ai, 0.22)
            p_human = 1.0 - p_ai

        if p_ai >= 0.5:
            raw_pred = "AI"
            mapped_pred = "FAKE"
            confidence = p_ai
        else:
            raw_pred = "Human"
            mapped_pred = "REAL"
            confidence = p_human

        class_probs = {
            "AI": round(p_ai, 4),
            "Human": round(p_human, 4),
            "FAKE": round(p_ai, 4),
            "REAL": round(p_human, 4)
        }

        return {
            "prediction": mapped_pred,
            "raw_prediction": raw_pred,
            "confidence": round(confidence, 4),
            "confidence_score": round(confidence * 100.0, 1),
            "fake_prob": round(p_ai, 4),
            "human_prob": round(p_human, 4),
            "class_probabilities": class_probs
        }

    def calculate_linguistic_anomalies(self, text: str) -> Dict[str, Any]:
        """
        Evaluates linguistic characteristics to assess probability of synthetic AI-generated text.
        Linguistic axioms:
        1. Human text exhibits rich vocabulary (high entropy & high TTR) -> Lower AI probability.
        2. Human text has varied sentence lengths / burstiness (std/mean >= 0.4) -> Lower AI probability.
        3. AI text exhibits uniform sentence cadence, repetitive n-grams, and formulaic discourse markers.
        """
        text_clean = text.strip() if text else ""
        if not text_clean:
            return {
                "fake_prob": 0.10,
                "entropy_anomaly": 10.0,
                "burstiness_anomaly": 10.0,
                "hallmark_anomaly": 0.0,
                "sentence_variation": 50.0,
                "entropy_score": 50.0,
                "total_words": 0,
                "sentence_count": 0,
                "markers_found": 0
            }

        words = re.findall(r'\b[a-zA-Z]+\b', text_clean.lower())
        total_words = len(words)
        if total_words == 0:
            return {
                "fake_prob": 0.10,
                "entropy_anomaly": 10.0,
                "burstiness_anomaly": 10.0,
                "hallmark_anomaly": 0.0,
                "sentence_variation": 50.0,
                "entropy_score": 50.0,
                "total_words": 0,
                "sentence_count": 0,
                "markers_found": 0
            }

        vocab = set(words)
        unique_words = len(vocab)
        ttr = unique_words / total_words

        # 1. Shannon Token Entropy & Vocabulary Diversity
        freqs: Dict[str, int] = {}
        for w in words:
            freqs[w] = freqs.get(w, 0) + 1
        entropy = -sum((c / total_words) * math.log2(c / total_words) for c in freqs.values())
        max_entropy = math.log2(total_words) if total_words > 1 else 1.0
        norm_entropy = entropy / max_entropy if max_entropy > 0 else 0.5

        entropy_anomaly = max(0.0, min(1.0, (1.0 - norm_entropy) * 3.5 + (1.0 - ttr) * 0.7))

        # 2. Sentence Length Variance & Burstiness
        raw_sentences = [s.strip() for s in re.split(r'[.!?]+', text_clean) if s.strip()]
        sentence_lengths = [
            len(re.findall(r'\b[a-zA-Z]+\b', s)) 
            for s in raw_sentences 
            if len(re.findall(r'\b[a-zA-Z]+\b', s)) > 0
        ]
        sentence_count = len(sentence_lengths)

        if sentence_count > 1:
            mean_len = sum(sentence_lengths) / sentence_count
            var_len = sum((l - mean_len) ** 2 for l in sentence_lengths) / sentence_count
            std_len = math.sqrt(var_len)
            burstiness = std_len / (mean_len + 1e-5)
            burstiness_anomaly = max(0.0, min(1.0, 1.0 - (burstiness / 0.50)))
        else:
            burstiness = 0.40
            burstiness_anomaly = 0.20

        # 3. AI Hallmark Discourse Markers
        lower_text = text_clean.lower()
        matched_markers = [m for m in self.AI_MARKERS if m in lower_text]
        marker_count = len(matched_markers)

        if marker_count >= 5:
            marker_boost = 0.50
        elif marker_count >= 3:
            marker_boost = 0.35
        elif marker_count >= 1:
            marker_boost = 0.15
        else:
            marker_boost = 0.0

        marker_density = marker_count / max(1, sentence_count)
        hallmark_anomaly = min(1.0, marker_density * 0.5 + marker_boost)

        # 4. Lexical Repetition (3-gram redundancy)
        if total_words >= 6:
            trigrams = [tuple(words[i:i+3]) for i in range(len(words)-2)]
            unique_trigrams = len(set(trigrams))
            trigram_repetition = 1.0 - (unique_trigrams / max(1, len(trigrams)))
            rep_anomaly = min(1.0, trigram_repetition * 3.5)
        else:
            rep_anomaly = 0.0

        # Weighted Synthetic Risk Score
        raw_score = (
            0.20 * entropy_anomaly +
            0.25 * burstiness_anomaly +
            0.45 * hallmark_anomaly +
            0.10 * rep_anomaly
        )

        if marker_count >= 5:
            raw_score = min(0.95, raw_score + 0.22)
        elif marker_count >= 3:
            raw_score = min(0.92, raw_score + 0.15)
        elif marker_count >= 1:
            raw_score = min(0.88, raw_score + 0.05)

        if total_words < 15:
            fake_prob = 0.12 + (raw_score * 0.40)
        elif total_words < 35:
            fake_prob = 0.10 + (raw_score * 0.70)
        else:
            fake_prob = max(0.05, min(0.95, raw_score))

        sentence_var_display = round(min(100.0, burstiness * 140.0), 1) if sentence_count > 1 else 60.0
        entropy_score_display = round(norm_entropy * 100.0, 1)

        return {
            "fake_prob": round(fake_prob, 4),
            "entropy_anomaly": round(entropy_anomaly * 100.0, 1),
            "burstiness_anomaly": round(burstiness_anomaly * 100.0, 1),
            "hallmark_anomaly": round(hallmark_anomaly * 100.0, 1),
            "sentence_variation": sentence_var_display,
            "entropy_score": entropy_score_display,
            "total_words": total_words,
            "sentence_count": sentence_count,
            "markers_found": marker_count
        }

    def predict(self, text: str, model_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluates text content using the TF-IDF + Logistic Regression pipeline.
        TF-IDF + Logistic Regression is the ONLY active text detection engine.
        Combines model prediction with forensic linguistic telemetry (entropy, burstiness, markers).
        """
        linguistic = self.calculate_linguistic_anomalies(text)
        if self.is_classifier_loaded and self.classifier is not None:
            try:
                clf_res = self.predict_classifier(text)
                return {**linguistic, **clf_res}
            except Exception as e:
                logger.warning(f"Text classifier inference failed; falling back to linguistic analyzer: {e}")
                return linguistic

        return linguistic
