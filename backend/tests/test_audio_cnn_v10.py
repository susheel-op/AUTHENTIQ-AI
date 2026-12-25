import io
import os
import sys
import time
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
import torch
from fastapi.testclient import TestClient
from app.main import app
from app.ml.audio_model import AudioModelService, AudioCNN, AudioMLP
from app.config import settings

client = TestClient(app)

def get_auth_headers():
    email = f"audiocnn_test_{int(time.time())}@authentiq.ai"
    password = "V10TesterPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "V10 Tester"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}

def test_v10_model_service_dual_loading():
    """
    Verifies that AudioModelService successfully loads both AudioCNN V10 (primary)
    and AudioMLP (fallback).
    """
    svc = AudioModelService()
    assert svc.is_loaded is True
    assert svc.is_cnn_loaded is True
    assert svc.is_mlp_loaded is True
    assert svc.get_active_model_name() == "AudioCNN-V10"
    assert svc.get_active_model_name("mlp") == "AudioMLP"

    # Forward pass check on AudioCNN
    dummy = torch.randn(1, 1, 80, 188)
    with torch.no_grad():
        out = svc.cnn_model(dummy)
    assert out.shape == torch.Size([1, 2])

def test_v10_prediction_and_forensics():
    """
    Verifies that AudioCNN V10 produces predictions and extracts forensic metrics
    for both real and synthetic audio demo samples.
    """
    demo_root = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio"
    real_path = demo_root / "real" / "real_audio_01.wav"
    fake_path = demo_root / "fake" / "fake_audio_01.wav"

    svc = AudioModelService()

    if real_path.exists():
        prob_cnn, forensics = svc.predict_with_forensics(str(real_path), model_type="cnn_v10")
        assert 0.0 <= prob_cnn <= 1.0
        assert "spectral" in forensics
        assert "harmonic" in forensics
        assert forensics["spectral"]["centroid_hz"] > 0
        assert forensics["harmonic"]["harmonic_energy_ratio"] > 0

    if fake_path.exists():
        prob_fake, forensics_fake = svc.predict_with_forensics(str(fake_path), model_type="cnn_v10")
        assert 0.0 <= prob_fake <= 1.0
        assert "spectral" in forensics_fake
        assert "harmonic" in forensics_fake

def test_audio_endpoint_default_v10():
    """
    Tests POST /api/v1/detect/audio default execution with AudioCNN V10.
    """
    headers = get_auth_headers()
    demo_root = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio"
    real_path = demo_root / "real" / "real_audio_01.wav"

    if real_path.exists():
        with open(real_path, "rb") as f:
            aud_bytes = f.read()

        res = client.post(
            "/api/v1/detect/audio",
            files={"file": ("real_audio_01.wav", aud_bytes, "audio/wav")},
            headers=headers
        )
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["type"] == "audio"
        assert "AudioCNN-V10" in data["summary"]
        assert len(data["artifacts"]) == 2
        assert data["artifacts"][0]["name"] == "Spectral Acoustic Distribution"
        assert data["artifacts"][1]["name"] == "Harmonic & Phase Energy Consistency"
        assert data["engineMode"] == "real"

def test_audio_endpoint_mlp_fallback():
    """
    Tests POST /api/v1/detect/audio?model=mlp fallback selection.
    """
    headers = get_auth_headers()
    demo_root = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio"
    real_path = demo_root / "real" / "real_audio_01.wav"

    if real_path.exists():
        with open(real_path, "rb") as f:
            aud_bytes = f.read()

        res = client.post(
            "/api/v1/detect/audio?model=mlp",
            files={"file": ("real_audio_01.wav", aud_bytes, "audio/wav")},
            headers=headers
        )
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert "AudioMLP" in data["summary"]
        assert len(data["artifacts"]) == 2

def test_multimodal_with_audio_cnn_v10():
    """
    Verifies that multimodal fusion correctly processes and integrates audio scored by AudioCNN V10.
    """
    headers = get_auth_headers()
    demo_root = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio"
    real_path = demo_root / "real" / "real_audio_01.wav"

    if real_path.exists():
        with open(real_path, "rb") as f:
            aud_bytes = f.read()

        res = client.post(
            "/api/v1/detect/multimodal",
            data={"text": "Multimodal forensic test with AudioCNN V10 evaluation."},
            files={"audioFile": ("real_audio_01.wav", aud_bytes, "audio/wav")},
            headers=headers
        )
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["breakdown"]["audio"] is not None
        assert data["breakdown"]["text"] is not None
