import io
import os
import sys
from pathlib import Path

# Add backend directory to sys.path regardless of execution location
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_auth_headers():
    email = "deep_tester@authentiq.ai"
    password = "deepTesterPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "Deep Tester"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}

def create_dummy_mp4_bytes():
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        temp_filename = f.name

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(temp_filename, fourcc, 10.0, (64, 64))
    for _ in range(10):
        frame = np.zeros((64, 64, 3), dtype=np.uint8)
        frame[:, :] = (0, 0, 255) # Red frame
        out.write(frame)
    out.release()

    with open(temp_filename, "rb") as f:
        data = f.read()

    try:
        os.remove(temp_filename)
    except Exception:
        pass
    return data

def test_settings_get_and_update():
    headers = get_auth_headers()
    # 1. Get settings
    res = client.get("/api/v1/settings", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "confidenceThreshold" in data
    assert "zeroRetention" in data

    # 2. Update settings
    update_res = client.post(
        "/api/v1/settings",
        json={"confidenceThreshold": 82.0, "zeroRetention": True, "name": "Updated Lead Analyst"},
        headers=headers
    )
    assert update_res.status_code == 200
    updated_data = update_res.json()
    assert updated_data["confidenceThreshold"] == 82.0
    assert updated_data["name"] == "Updated Lead Analyst"

def test_video_detection():
    headers = get_auth_headers()
    mp4_bytes = create_dummy_mp4_bytes()
    res = client.post(
        "/api/v1/detect/video",
        files={"file": ("test_clip.mp4", io.BytesIO(mp4_bytes), "video/mp4")},
        headers=headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["type"] == "video"
    assert data["breakdown"]["video"] > 0
    assert data["breakdown"]["image"] is None # Video-only does NOT fabricate image score
    assert data["breakdown"]["audio"] is None # Video-only does NOT fabricate audio score

def test_image_forensics_computation():
    from PIL import Image
    from app.services.image_service import compute_image_forensics
    import math

    # Create a test synthetic pattern image
    img = Image.new("RGB", (128, 128), color=(100, 150, 200))
    res = compute_image_forensics(img)
    
    assert "ela" in res
    assert "high_freq" in res
    assert "noise" in res

    # Verify finite numeric values
    for group in [res["ela"], res["high_freq"], res["noise"]]:
        for k, v in group.items():
            assert math.isfinite(v), f"Metric {k} is not finite: {v}"

    assert res["ela"]["mean_error"] >= 0.0
    assert 0.0 <= res["ela"]["anomalyScore"] <= 100.0
    assert 0.0 <= res["high_freq"]["anomalyScore"] <= 100.0
    assert 0.0 <= res["noise"]["anomalyScore"] <= 100.0

def test_image_detection_forensic_artifacts():
    headers = get_auth_headers()
    from PIL import Image
    img = Image.new("RGB", (224, 224), color=(200, 50, 50))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    res = client.post(
        "/api/v1/detect/image",
        files={"file": ("test_forensic.png", buf, "image/png")},
        headers=headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["type"] == "image"
    assert len(data["artifacts"]) == 3
    
    artifact_names = [a["name"] for a in data["artifacts"]]
    assert "Error Level Analysis (ELA)" in artifact_names
    assert "High-Frequency Residual Analysis" in artifact_names
    assert "Noise Residual Statistics" in artifact_names

def test_audio_detection_forensic_artifacts():
    headers = get_auth_headers()
    # Use existing sample audio from demo_samples
    cand_path = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio" / "real" / "real_audio_01.wav"
    if not cand_path.exists():
        cand_path = Path(__file__).resolve().parent.parent / "demo_samples" / "audio" / "real" / "real_audio_01.wav"
    
    if cand_path.exists():
        with open(cand_path, "rb") as f:
            res = client.post(
                "/api/v1/detect/audio",
                files={"file": ("test_voice.wav", f, "audio/wav")},
                headers=headers
            )
            assert res.status_code == 200
            data = res.json()
            assert data["success"] is True
            assert data["type"] == "audio"
            assert len(data["artifacts"]) >= 2
            artifact_names = [a["name"] for a in data["artifacts"]]
            assert "Spectral Acoustic Distribution" in artifact_names
            assert "Harmonic & Phase Energy Consistency" in artifact_names

def test_unauthenticated_all_detect_routes():
    # Verify all detect routes reject unauthenticated requests
    for route in ["/api/v1/detect/text", "/api/v1/detect/image", "/api/v1/detect/audio", "/api/v1/detect/video", "/api/v1/detect/multimodal", "/api/v1/history", "/api/v1/reports", "/api/v1/settings"]:
        res = client.get(route)
        assert res.status_code in [401, 405]

def test_image_forensics_determinism_and_formats():
    from PIL import Image
    from app.services.image_service import compute_image_forensics
    import math

    # Create random synthetic image
    arr = np.random.RandomState(42).randint(0, 255, (128, 128, 3), dtype=np.uint8)
    img1 = Image.fromarray(arr)
    
    res1 = compute_image_forensics(img1)
    res2 = compute_image_forensics(img1)
    
    # 1. Determinism
    assert res1 == res2, "Image forensic calculations must be strictly deterministic."
    
    # 2. Metric validity
    for group in ["ela", "high_freq", "noise"]:
        for metric, val in res1[group].items():
            assert math.isfinite(val), f"Metric {group}.{metric} is not finite: {val}"
            if metric not in ["noise_mean"]:
                assert val >= 0.0, f"Metric {group}.{metric} must be non-negative: {val}"
    
    # noise_mean should be centered around zero for residual
    assert abs(res1["noise"]["noise_mean"]) < 50.0

    # 3. Small / edge case image handling
    small_img = Image.new("RGB", (1, 1), color=(255, 255, 255))
    res_small = compute_image_forensics(small_img)
    assert res_small["ela"]["mean_error"] >= 0.0

def test_image_corrupted_upload_handling():
    headers = get_auth_headers()
    corrupt_bytes = b"NOT_A_VALID_IMAGE_STREAM_BINARY_DATA"
    res = client.post(
        "/api/v1/detect/image",
        files={"file": ("corrupt.png", io.BytesIO(corrupt_bytes), "image/png")},
        headers=headers
    )
    assert res.status_code == 400
    data = res.json()
    assert "detail" in data
    assert data["detail"]["code"] in ["CORRUPTED_MEDIA", "INVALID_FILE"]

def test_audio_forensics_determinism_and_metrics():
    import wave
    import struct
    import math
    import tempfile
    from app.ml.model_manager import model_manager

    # Generate deterministic 1-second 440Hz sine wave
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(22050)
        samples = [int(32767 * 0.5 * np.sin(2 * np.pi * 440 * i / 22050)) for i in range(22050)]
        data = struct.pack('<' + ('h' * len(samples)), *samples)
        wav_file.writeframes(data)
    
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        temp_wav_path = f.name
        f.write(buf.getvalue())

    try:
        if model_manager.audio_service and model_manager.audio_service.is_loaded:
            feat1, foren1 = model_manager.audio_service.extract_features_and_forensics(temp_wav_path)
            feat2, foren2 = model_manager.audio_service.extract_features_and_forensics(temp_wav_path)

            # Determinism
            assert np.allclose(feat1, feat2), "Audio feature extraction must be deterministic."
            assert foren1 == foren2, "Audio forensics must be strictly deterministic."

            # Metric validity
            spec = foren1["spectral"]
            harm = foren1["harmonic"]

            for k, v in spec.items():
                assert math.isfinite(v), f"Spectral metric {k} is not finite: {v}"
                assert v >= 0.0, f"Spectral metric {k} must be non-negative: {v}"

            for k, v in harm.items():
                assert math.isfinite(v), f"Harmonic metric {k} is not finite: {v}"
                assert v >= 0.0, f"Harmonic metric {k} must be non-negative: {v}"

            # Harmonic + Percussive ratio sum to ~100%
            total_ratio = harm["harmonic_energy_ratio"] + harm["percussive_energy_ratio"]
            assert abs(total_ratio - 100.0) < 0.2, f"HPSS energy ratios must sum to 100%, got {total_ratio}"
    finally:
        try:
            os.remove(temp_wav_path)
        except Exception:
            pass

def test_audio_corrupted_upload_handling():
    headers = get_auth_headers()
    corrupt_bytes = b"RIFF____WAVEfmt_BROKEN_BINARY_HEADER"
    res = client.post(
        "/api/v1/detect/audio",
        files={"file": ("corrupt.wav", io.BytesIO(corrupt_bytes), "audio/wav")},
        headers=headers
    )
    assert res.status_code == 400
    data = res.json()
    assert "detail" in data
    assert data["detail"]["code"] in ["CORRUPTED_MEDIA", "INVALID_FILE"]

def test_image_forensics_signal_sensitivity():
    """
    Verifies that image forensic metrics (ELA, High-Frequency, Noise Residual)
    dynamically and genuinely respond to signal variations:
    A smooth image must yield lower ELA and residual noise variance than a heavily textured/noisy image.
    """
    from PIL import Image
    from app.services.image_service import compute_image_forensics

    # 1. Smooth flat image
    smooth_arr = np.full((128, 128, 3), fill_value=128, dtype=np.uint8)
    smooth_img = Image.fromarray(smooth_arr)
    smooth_forensics = compute_image_forensics(smooth_img)

    # 2. High-frequency noisy texture image
    noisy_arr = np.random.RandomState(42).randint(0, 255, (128, 128, 3), dtype=np.uint8)
    noisy_img = Image.fromarray(noisy_arr)
    noisy_forensics = compute_image_forensics(noisy_img)

    # High frequency energy and noise std must be higher for noisy image
    assert noisy_forensics["high_freq"]["high_frequency_energy"] > smooth_forensics["high_freq"]["high_frequency_energy"]
    assert noisy_forensics["high_freq"]["residual_std"] > smooth_forensics["high_freq"]["residual_std"]
    assert noisy_forensics["noise"]["noise_std"] > smooth_forensics["noise"]["noise_std"]
    assert noisy_forensics["high_freq"]["anomalyScore"] > smooth_forensics["high_freq"]["anomalyScore"]
    assert noisy_forensics["noise"]["anomalyScore"] > smooth_forensics["noise"]["anomalyScore"]

def test_audio_forensics_signal_sensitivity():
    """
    Verifies that audio forensic metrics (Spectral Flatness, HPSS Harmonic Ratio, ZCR, Centroid)
    dynamically and genuinely respond to signal variations:
    A pure harmonic sine tone must produce high harmonic ratio (>95%) and near-zero spectral flatness,
    whereas white noise must produce lower harmonic ratio (~50%), high spectral flatness (>0.5), and high anomaly score.
    """
    import wave
    import tempfile
    from app.ml.model_manager import model_manager

    # 1. Generate 440 Hz Sine Tone (Pure Harmonic)
    sine_samples = (32767 * 0.6 * np.sin(2 * np.pi * 440 * np.linspace(0, 1.0, 22050))).astype(np.int16)
    buf_sine = io.BytesIO()
    with wave.open(buf_sine, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(sine_samples.tobytes())

    # 2. Generate White Noise (Aperiodic / Percussive / Flat)
    noise_samples = np.random.RandomState(42).randint(-20000, 20000, size=22050, dtype=np.int16)
    buf_noise = io.BytesIO()
    with wave.open(buf_noise, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(noise_samples.tobytes())

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f_sine:
        sine_path = f_sine.name
        f_sine.write(buf_sine.getvalue())

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f_noise:
        noise_path = f_noise.name
        f_noise.write(buf_noise.getvalue())

    try:
        if model_manager.audio_service and model_manager.audio_service.is_loaded:
            _, sine_forensics = model_manager.audio_service.extract_features_and_forensics(sine_path)
            _, noise_forensics = model_manager.audio_service.extract_features_and_forensics(noise_path)

            # Harmonic energy ratio: Sine (~99.8%) > White Noise (~50.1%)
            assert sine_forensics["harmonic"]["harmonic_energy_ratio"] > noise_forensics["harmonic"]["harmonic_energy_ratio"]
            assert sine_forensics["harmonic"]["harmonic_energy_ratio"] >= 95.0
            assert noise_forensics["harmonic"]["harmonic_energy_ratio"] <= 70.0

            # Spectral Flatness: White Noise (>0.4) > Sine Wave (<0.01)
            assert noise_forensics["spectral"]["spectral_flatness"] > sine_forensics["spectral"]["spectral_flatness"]
            assert noise_forensics["spectral"]["spectral_flatness"] > 0.4
            assert sine_forensics["spectral"]["spectral_flatness"] < 0.01

            # Centroid & ZCR: Noise > Sine
            assert noise_forensics["spectral"]["centroid_hz"] > sine_forensics["spectral"]["centroid_hz"]
            assert noise_forensics["spectral"]["zero_crossing_rate"] > sine_forensics["spectral"]["zero_crossing_rate"]

            # Anomaly Scores: Noise > Sine
            assert noise_forensics["harmonic"]["anomalyScore"] > sine_forensics["harmonic"]["anomalyScore"]
            assert noise_forensics["spectral"]["anomalyScore"] > sine_forensics["spectral"]["anomalyScore"]
    finally:
        for p in [sine_path, noise_path]:
            try:
                os.remove(p)
            except Exception:
                pass

def test_audio_demo_samples_validation():
    """
    Validates that:
    1. All audio demo samples exist, are readable, non-empty speech files, and archives are preserved.
    2. Expected metadata exists in demo_samples/metadata.json.
    3. Production audio detection route processes all demo files successfully.
    """
    import json
    from pathlib import Path
    
    workspace_root = Path(__file__).resolve().parent.parent.parent
    demo_audio_dir = workspace_root / "demo_samples" / "audio"
    metadata_file = workspace_root / "demo_samples" / "metadata.json"
    
    # 1. Metadata check
    assert metadata_file.exists(), "metadata.json must exist"
    with open(metadata_file, "r") as f:
        meta = json.load(f)
    audio_meta = [m for m in meta if m.get("modality") == "audio"]
    assert len(audio_meta) == 4, f"Expected 4 audio metadata entries, got {len(audio_meta)}"
    
    # 2. Archive preservation
    archive_dir = demo_audio_dir / "archive"
    assert archive_dir.exists(), "Audio archive directory must exist to preserve diagnostic samples"
    assert (archive_dir / "real" / "tone_real_audio_01.wav").exists()
    assert (archive_dir / "fake" / "tone_fake_audio_01.wav").exists()
    
    # 3. Active speech demo files check & endpoint processing
    headers = get_auth_headers()
    expected_files = [
        ("real", "real_audio_01.wav"),
        ("real", "real_audio_02.wav"),
        ("fake", "fake_audio_01.wav"),
        ("fake", "fake_audio_02.wav")
    ]
    
    for folder, filename in expected_files:
        sample_path = demo_audio_dir / folder / filename
        assert sample_path.exists(), f"Demo audio file missing: {sample_path}"
        assert sample_path.stat().st_size > 1000, f"Demo file suspiciously small: {sample_path}"
        
        # Test endpoint processing
        with open(sample_path, "rb") as f:
            res = client.post(
                "/api/v1/detect/audio",
                files={"file": (filename, f, "audio/wav")},
                headers=headers
            )
        assert res.status_code == 200, f"Endpoint failed on {filename}: {res.text}"
        data = res.json()
        assert data["success"] is True
        assert data["type"] == "audio"
        assert len(data["artifacts"]) >= 2
        assert "confidenceScore" in data




