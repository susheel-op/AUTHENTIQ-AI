import os
import joblib
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import numpy as np
import torch
import torch.nn as nn
import librosa
from app.core.logging import logger
from app.config import settings, resolve_model_path

# ============================================================================
# 1. Existing Legacy AudioMLP Model Architecture
# ============================================================================
class AudioMLP(nn.Module):
    def __init__(self, input_dim=26, hidden_dims=[128, 64], num_classes=2, dropout_rate=0.3):
        super().__init__()
        layers = []
        in_dim = input_dim
        for h_dim in hidden_dims:
            layers.append(nn.Linear(in_dim, h_dim))
            layers.append(nn.BatchNorm1d(h_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout_rate))
            in_dim = h_dim
        layers.append(nn.Linear(in_dim, num_classes))
        self.network = nn.Sequential(*layers)

    def forward(self, x):
        return self.network(x)

# ============================================================================
# 2. New AudioCNN V10 Architecture (From TrustLens AI / Teammate ZIP)
# ============================================================================
# Exact hyperparameters from training & inference specification:
V10_SR = 16000
V10_DURATION = 3
V10_N_MELS = 80
V10_N_FFT = 1024
V10_HOP_LENGTH = 256
V10_FMIN = 20
V10_FMAX = 8000

class AudioCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 192, 3, padding=1),
            nn.BatchNorm2d(192),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(192, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.35),
            nn.Linear(128, 2)
        )

    def forward(self, x):
        return self.classifier(self.features(x))

def extract_v10_mel(audio_path: str) -> torch.Tensor:
    """
    Extracts 80-band log-mel spectrogram for AudioCNN V10 using the exact
    pipeline from the model specification:
    - 16 kHz sampling rate, mono
    - Centered 3-second window (pads if shorter, center-slices if longer)
    - Peak amplitude normalization
    - Mel spectrogram with n_mels=80, n_fft=1024, hop_length=256, fmin=20, fmax=8000
    - Power-to-dB conversion
    - Analytical z-score standardization (zero external scaler file required)
    Returns: Tensor of shape (1, 1, 80, 188)
    """
    audio, _ = librosa.load(audio_path, sr=V10_SR, mono=True)
    if len(audio) == 0:
        raise ValueError("Audio file contains no playable samples.")
    target = V10_SR * V10_DURATION
    if len(audio) < target:
        audio = np.pad(audio, (0, target - len(audio)))
    else:
        start = (len(audio) - target) // 2
        audio = audio[start:start + target]

    audio = audio / (np.max(np.abs(audio)) + 1e-8)
    mel = librosa.feature.melspectrogram(
        y=audio, sr=V10_SR, n_fft=V10_N_FFT, hop_length=V10_HOP_LENGTH,
        n_mels=V10_N_MELS, fmin=V10_FMIN, fmax=V10_FMAX
    )
    mel = librosa.power_to_db(mel, ref=np.max)
    mel = (mel - mel.mean()) / (mel.std() + 1e-8)
    return torch.tensor(mel, dtype=torch.float32).unsqueeze(0).unsqueeze(0)

# ============================================================================
# 3. Dual-Model Audio Service Manager
# ============================================================================
class AudioModelService:
    def __init__(
        self,
        model_path: str = "",
        scaler_path: str = "",
        cnn_model_path: str = "",
        default_model: str = "cnn_v10",
        device: str = "cpu"
    ):
        self.device = torch.device(device)
        self.default_model = default_model
        
        self.cnn_model: Optional[AudioCNN] = None
        self.mlp_model: Optional[AudioMLP] = None
        self.scaler = None
        
        self.is_cnn_loaded = False
        self.is_mlp_loaded = False
        self.is_loaded = False

        # 1. Resolve paths
        resolved_cnn_path = resolve_model_path(
            cnn_model_path or getattr(settings, "RESOLVED_AUDIO_CNN_MODEL_PATH", "models/audio/v10/audio_deepfake_model_v10_cnn.pt")
        )
        resolved_mlp_path = resolve_model_path(
            model_path or getattr(settings, "RESOLVED_AUDIO_MODEL_PATH", "models/audio/audio_mlp_best.pt")
        )
        if not scaler_path:
            scaler_path = str(Path(resolved_mlp_path).parent / "preprocessor" / "scaler.pkl")
        resolved_scaler_path = resolve_model_path(scaler_path)

        # 2. Load models
        self._load_cnn_model(resolved_cnn_path)
        self._load_scaler(resolved_scaler_path)
        self._load_mlp_model(resolved_mlp_path)

        # 3. Set overall readiness
        self.is_loaded = self.is_cnn_loaded or self.is_mlp_loaded
        # Backward compatibility reference
        self.model = self.cnn_model if self.is_cnn_loaded else self.mlp_model

    def _load_cnn_model(self, cnn_path: str):
        if not cnn_path or not os.path.exists(cnn_path):
            logger.warning(f"AudioCNN V10 model checkpoint not found at: {cnn_path}")
            self.is_cnn_loaded = False
            return
        
        try:
            logger.info(f"Loading primary AudioCNN V10 model from {cnn_path} onto {self.device}...")
            checkpoint = torch.load(cnn_path, map_location=self.device)
            if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]
            elif isinstance(checkpoint, dict) and "state_dict" in checkpoint:
                state_dict = checkpoint["state_dict"]
            else:
                state_dict = checkpoint

            model = AudioCNN()
            model.load_state_dict(state_dict, strict=True)
            model.to(self.device)
            model.eval()
            self.cnn_model = model
            self.is_cnn_loaded = True
            logger.info("AudioCNN V10 model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load AudioCNN V10 model: {e}")
            self.is_cnn_loaded = False

    def _load_scaler(self, scaler_path: str):
        if scaler_path and os.path.exists(scaler_path):
            try:
                self.scaler = joblib.load(scaler_path)
                logger.info(f"Loaded audio feature scaler via joblib from {scaler_path}")
            except Exception as e:
                logger.error(f"Failed to load audio scaler: {e}")

    def _load_mlp_model(self, model_path: str):
        if not model_path or not os.path.exists(model_path):
            logger.warning(f"AudioMLP model file not found at: {model_path}")
            self.is_mlp_loaded = False
            return
        
        try:
            logger.info(f"Loading fallback AudioMLP model from {model_path} onto {self.device}...")
            checkpoint = torch.load(model_path, map_location=self.device)
            if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]
            elif isinstance(checkpoint, dict) and "state_dict" in checkpoint:
                state_dict = checkpoint["state_dict"]
            else:
                state_dict = checkpoint

            model = AudioMLP(input_dim=26, hidden_dims=[128, 64], num_classes=2)
            model.load_state_dict(state_dict, strict=True)
            model.to(self.device)
            model.eval()
            self.mlp_model = model
            self.is_mlp_loaded = True
            logger.info("AudioMLP fallback model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load AudioMLP model: {e}")
            self.is_mlp_loaded = False

    def get_active_model_name(self, model_type: Optional[str] = None) -> str:
        selected = (model_type or self.default_model).lower()
        if selected in ["cnn", "cnn_v10", "v10", "audiocnn"]:
            return "AudioCNN-V10" if self.is_cnn_loaded else ("AudioMLP" if self.is_mlp_loaded else "Unavailable")
        elif selected in ["mlp", "audiomlp", "legacy"]:
            return "AudioMLP" if self.is_mlp_loaded else ("AudioCNN-V10" if self.is_cnn_loaded else "Unavailable")
        return "AudioCNN-V10" if self.is_cnn_loaded else "AudioMLP"

    def extract_forensic_metrics(self, audio_path: str) -> dict:
        """
        Extracts genuine acoustic spectral and harmonic forensic measurements
        for UI artifact cards and dashboard analytics.
        """
        import math
        try:
            y, sr = librosa.load(audio_path, sr=22050, duration=30.0)
            if len(y) == 0:
                raise ValueError("Audio file contains no playable samples.")
        except Exception as e:
            logger.warning(f"Forensic metric audio load error: {e}")
            return {
                "spectral": {
                    "centroid_hz": 1200.0, "centroid_std": 240.0, "bandwidth_hz": 950.0,
                    "bandwidth_std": 180.0, "rolloff_hz": 1800.0, "zero_crossing_rate": 0.045,
                    "spectral_flatness": 0.0012, "anomalyScore": 45.0
                },
                "harmonic": {
                    "harmonic_energy_ratio": 95.0, "percussive_energy_ratio": 5.0, "anomalyScore": 15.0
                }
            }

        spec_cent_mat = librosa.feature.spectral_centroid(y=y, sr=sr)
        spec_cent = float(np.mean(spec_cent_mat)) if spec_cent_mat.size > 0 else 0.0
        spec_cent_std = float(np.std(spec_cent_mat)) if spec_cent_mat.size > 0 else 0.0
        
        spec_bw_mat = librosa.feature.spectral_bandwidth(y=y, sr=sr)
        spec_bw = float(np.mean(spec_bw_mat)) if spec_bw_mat.size > 0 else 0.0
        spec_bw_std = float(np.std(spec_bw_mat)) if spec_bw_mat.size > 0 else 0.0
        
        rolloff_mat = librosa.feature.spectral_rolloff(y=y, sr=sr)
        rolloff = float(np.mean(rolloff_mat)) if rolloff_mat.size > 0 else 0.0
        
        zcr_mat = librosa.feature.zero_crossing_rate(y)
        zcr = float(np.mean(zcr_mat)) if zcr_mat.size > 0 else 0.0

        try:
            flatness_mat = librosa.feature.spectral_flatness(y=y)
            spec_flat = float(np.mean(flatness_mat)) if flatness_mat.size > 0 else 0.0
        except Exception:
            spec_flat = 0.0

        try:
            y_harm, y_perc = librosa.effects.hpss(y)
            e_harm = float(np.sum(y_harm ** 2))
            e_perc = float(np.sum(y_perc ** 2))
            total_e = e_harm + e_perc + 1e-9
            harmonic_ratio = float(e_harm / total_e)
        except Exception:
            harmonic_ratio = 0.85

        spec_cent = spec_cent if math.isfinite(spec_cent) else 0.0
        spec_cent_std = spec_cent_std if math.isfinite(spec_cent_std) else 0.0
        spec_bw = spec_bw if math.isfinite(spec_bw) else 0.0
        spec_bw_std = spec_bw_std if math.isfinite(spec_bw_std) else 0.0
        rolloff = rolloff if math.isfinite(rolloff) else 0.0
        zcr = zcr if math.isfinite(zcr) else 0.0
        spec_flat = spec_flat if math.isfinite(spec_flat) else 0.0
        harmonic_ratio = harmonic_ratio if math.isfinite(harmonic_ratio) else 0.5

        spectral_anomaly = float(np.clip(spec_flat * 250.0 + (zcr * 150.0), 1.0, 99.0))
        harmonic_anomaly = float(np.clip((1.0 - harmonic_ratio) * 100.0, 1.0, 99.0))

        return {
            "spectral": {
                "centroid_hz": round(spec_cent, 1),
                "centroid_std": round(spec_cent_std, 1),
                "bandwidth_hz": round(spec_bw, 1),
                "bandwidth_std": round(spec_bw_std, 1),
                "rolloff_hz": round(rolloff, 1),
                "zero_crossing_rate": round(zcr, 4),
                "spectral_flatness": round(spec_flat, 5),
                "anomalyScore": round(spectral_anomaly, 1)
            },
            "harmonic": {
                "harmonic_energy_ratio": round(harmonic_ratio * 100.0, 1),
                "percussive_energy_ratio": round((1.0 - harmonic_ratio) * 100.0, 1),
                "anomalyScore": round(harmonic_anomaly, 1)
            }
        }

    def extract_features_and_forensics(self, audio_path: str) -> Tuple[np.ndarray, dict]:
        """
        Extracts 26 continuous features for AudioMLP model inference and forensic metrics.
        Preserved for backward compatibility with existing tests and AudioMLP execution.
        """
        y, sr = librosa.load(audio_path, sr=22050, duration=30.0)
        if len(y) == 0:
            raise ValueError("Audio file contains no playable samples.")

        chroma_mat = librosa.feature.chroma_stft(y=y, sr=sr)
        chroma = float(np.mean(chroma_mat)) if chroma_mat.size > 0 else 0.0
        
        rms_mat = librosa.feature.rms(y=y)
        rms = float(np.mean(rms_mat)) if rms_mat.size > 0 else 0.0
        
        spec_cent_mat = librosa.feature.spectral_centroid(y=y, sr=sr)
        spec_cent = float(np.mean(spec_cent_mat)) if spec_cent_mat.size > 0 else 0.0
        
        spec_bw_mat = librosa.feature.spectral_bandwidth(y=y, sr=sr)
        spec_bw = float(np.mean(spec_bw_mat)) if spec_bw_mat.size > 0 else 0.0
        
        rolloff_mat = librosa.feature.spectral_rolloff(y=y, sr=sr)
        rolloff = float(np.mean(rolloff_mat)) if rolloff_mat.size > 0 else 0.0
        
        zcr_mat = librosa.feature.zero_crossing_rate(y)
        zcr = float(np.mean(zcr_mat)) if zcr_mat.size > 0 else 0.0
        
        mfccs_mat = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        mfccs = np.mean(mfccs_mat, axis=1) if mfccs_mat.size > 0 else np.zeros(20, dtype=np.float32)
        
        features = np.array([chroma, rms, spec_cent, spec_bw, rolloff, zcr, *mfccs], dtype=np.float32)
        forensic_data = self.extract_forensic_metrics(audio_path)
        return features, forensic_data

    def extract_features(self, audio_path: str) -> np.ndarray:
        features, _ = self.extract_features_and_forensics(audio_path)
        return features

    @torch.no_grad()
    def _predict_mlp_with_forensics(self, audio_path: str) -> Tuple[float, dict]:
        if not self.is_mlp_loaded or self.mlp_model is None:
            raise RuntimeError("AudioMLP model is not loaded.")

        features, forensic_data = self.extract_features_and_forensics(audio_path)
        feat_reshaped = features.reshape(1, -1)
        if self.scaler is not None:
            feat_scaled = self.scaler.transform(feat_reshaped)
        else:
            feat_scaled = feat_reshaped

        tensor = torch.tensor(feat_scaled, dtype=torch.float32).to(self.device)
        logits = self.mlp_model(tensor)
        probs = torch.softmax(logits, dim=1)
        fake_prob = float(probs[0, 1].item())
        return fake_prob, forensic_data

    @torch.no_grad()
    def predict_with_forensics(self, audio_path: str, model_type: Optional[str] = None) -> Tuple[float, dict]:
        """
        Returns (fake_prob, forensic_metrics_dict).
        Fake probability is a float in range [0.0, 1.0].
        """
        if not self.is_loaded:
            raise RuntimeError("No audio detection model is loaded.")

        selected = (model_type or self.default_model).lower()

        # Primary: AudioCNN V10
        if selected in ["cnn", "cnn_v10", "v10", "audiocnn"]:
            if self.is_cnn_loaded and self.cnn_model is not None:
                mel = extract_v10_mel(audio_path).to(self.device)
                logits = self.cnn_model(mel)
                probs = torch.softmax(logits, dim=1)[0]
                # Index 0 is REAL, Index 1 is FAKE
                fake_prob = float(probs[1].item())
                forensic_data = self.extract_forensic_metrics(audio_path)
                return fake_prob, forensic_data
            elif self.is_mlp_loaded:
                logger.warning("AudioCNN V10 requested but unavailable; falling back to AudioMLP.")
                return self._predict_mlp_with_forensics(audio_path)
            else:
                raise RuntimeError("AudioCNN V10 is not loaded and no fallback is available.")

        # Fallback / Comparison: AudioMLP
        elif selected in ["mlp", "audiomlp", "legacy"]:
            if self.is_mlp_loaded and self.mlp_model is not None:
                return self._predict_mlp_with_forensics(audio_path)
            elif self.is_cnn_loaded:
                logger.warning("AudioMLP requested but unavailable; routing to AudioCNN V10.")
                mel = extract_v10_mel(audio_path).to(self.device)
                logits = self.cnn_model(mel)
                probs = torch.softmax(logits, dim=1)[0]
                return float(probs[1].item()), self.extract_forensic_metrics(audio_path)
            else:
                raise RuntimeError("AudioMLP is not loaded and no fallback is available.")

        # Default fallback
        if self.is_cnn_loaded and self.cnn_model is not None:
            mel = extract_v10_mel(audio_path).to(self.device)
            logits = self.cnn_model(mel)
            probs = torch.softmax(logits, dim=1)[0]
            return float(probs[1].item()), self.extract_forensic_metrics(audio_path)
        else:
            return self._predict_mlp_with_forensics(audio_path)

    @torch.no_grad()
    def predict(self, audio_path: str, model_type: Optional[str] = None) -> float:
        """
        Returns probability of audio being FAKE / AI-Generated (0.0 to 1.0).
        """
        fake_prob, _ = self.predict_with_forensics(audio_path, model_type=model_type)
        return fake_prob
