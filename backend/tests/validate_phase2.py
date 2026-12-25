import io
import os
import sys
from pathlib import Path

# Add backend directory to sys.path regardless of execution location
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import struct
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_auth_headers():
    email = "phase2_tester@authentiq.ai"
    password = "testerPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "Phase 2 Auditor"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}

def create_dummy_png(color=(255, 0, 0)):
    img = Image.new("RGB", (224, 224), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()

def create_dummy_wav():
    import wave
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wav_file:
        wav_file.setnchannels(1) # mono
        wav_file.setsampwidth(2) # 16-bit
        wav_file.setframerate(22050)
        # Generate 1 sec sine wave
        samples = [int(32767 * 0.5 * np.sin(2 * np.pi * 440 * i / 22050)) for i in range(22050)]
        data = struct.pack('<' + ('h' * len(samples)), *samples)
        wav_file.writeframes(data)
    buf.seek(0)
    return buf.getvalue()

# 1. Health & Status
def test_phase2_health():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "engines" in data
    for eng_key in ["image", "audio", "text", "video"]:
        eng_val = data["engines"][eng_key]
        st = eng_val.get("status") if isinstance(eng_val, dict) else eng_val
        assert st == "operational", f"Engine {eng_key} expected operational, got {st}"

def test_phase2_system_status():
    res = client.get("/api/v1/system/status")
    assert res.status_code == 200
    data = res.json()
    assert data["overallHealthScore"] > 0
    assert len(data["engines"]) == 5

# 2. Text Detection
def test_phase2_text_detection_variations():
    headers = get_auth_headers()
    # Human-like text
    t1 = "The quick brown fox jumps over the lazy dog. Yesterday I walked in the park and enjoyed a pleasant sunset with my family."
    r1 = client.post("/api/v1/detect/text", json={"text": t1}, headers=headers)
    assert r1.status_code == 200
    d1 = r1.json()
    assert 0 <= d1["confidenceScore"] <= 100
    assert d1["type"] == "text"
    assert len(d1["artifacts"]) >= 2

    # Structured text
    t2 = "Furthermore, it is imperative to consider the multifaceted implications of this paradigm shift. In summary, the synthesized framework provides optimal results."
    r2 = client.post("/api/v1/detect/text", json={"text": t2}, headers=headers)
    assert r2.status_code == 200
    d2 = r2.json()
    assert 0 <= d2["confidenceScore"] <= 100

    # Short text
    t3 = "Hello world."
    r3 = client.post("/api/v1/detect/text", json={"text": t3}, headers=headers)
    assert r3.status_code == 200
    d3 = r3.json()
    assert 0 <= d3["confidenceScore"] <= 100

# 3. Image Detection
def test_phase2_image_detection():
    headers = get_auth_headers()
    png_bytes = create_dummy_png()
    res = client.post(
        "/api/v1/detect/image",
        files={"file": ("test_sample.png", io.BytesIO(png_bytes), "image/png")},
        headers=headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["type"] == "image"
    assert data["engineMode"] == "real"
    assert 0 <= data["confidenceScore"] <= 100
    assert data["breakdown"]["image"] == data["confidenceScore"]

# 4. Audio Detection
def test_phase2_audio_detection():
    headers = get_auth_headers()
    wav_bytes = create_dummy_wav()
    res = client.post(
        "/api/v1/detect/audio",
        files={"file": ("test_speech.wav", io.BytesIO(wav_bytes), "audio/wav")},
        headers=headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["type"] == "audio"
    assert data["engineMode"] == "real"
    assert 0 <= data["confidenceScore"] <= 100
    assert data["breakdown"]["audio"] == data["confidenceScore"]

# 5. Multimodal Dynamic Fusion Tests
def test_phase2_multimodal_fusion():
    headers = get_auth_headers()
    png_bytes = create_dummy_png()
    wav_bytes = create_dummy_wav()

    # Test A: Text Only
    r_a = client.post("/api/v1/detect/multimodal", data={"text": "Multimodal test text snippet."}, headers=headers)
    assert r_a.status_code == 200
    d_a = r_a.json()
    assert d_a["breakdown"]["text"] > 0
    assert d_a["breakdown"]["image"] is None
    assert d_a["breakdown"]["audio"] is None

    # Test B: Text + Image
    r_b = client.post(
        "/api/v1/detect/multimodal",
        data={"text": "Multimodal text with image."},
        files={"imageFile": ("test.png", io.BytesIO(png_bytes), "image/png")},
        headers=headers
    )
    assert r_b.status_code == 200
    d_b = r_b.json()
    assert d_b["breakdown"]["text"] > 0
    assert d_b["breakdown"]["image"] > 0
    assert d_b["breakdown"]["audio"] is None

    # Test C: Text + Image + Audio
    r_c = client.post(
        "/api/v1/detect/multimodal",
        data={"text": "Multimodal text with image and audio."},
        files={
            "imageFile": ("test.png", io.BytesIO(png_bytes), "image/png"),
            "audioFile": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")
        },
        headers=headers
    )
    assert r_c.status_code == 200
    d_c = r_c.json()
    assert d_c["breakdown"]["text"] > 0
    assert d_c["breakdown"]["image"] > 0
    assert d_c["breakdown"]["audio"] > 0

# 6. History & Deletion
def test_phase2_history_operations():
    headers = get_auth_headers()
    # Fetch history list
    res = client.get("/api/v1/history", headers=headers)
    assert res.status_code == 200
    items = res.json()
    assert len(items) > 0
    target_id = items[0]["id"]

    # Fetch detail
    res_detail = client.get(f"/api/v1/history/{target_id}", headers=headers)
    assert res_detail.status_code == 200
    detail = res_detail.json()
    assert detail["id"] == target_id

    # Delete item
    res_del = client.delete(f"/api/v1/history/{target_id}", headers=headers)
    assert res_del.status_code == 200
    assert res_del.json()["success"] is True

# 7. Reports
def test_phase2_reports_operations():
    headers = get_auth_headers()
    # First get an analysis record
    hist_res = client.get("/api/v1/history", headers=headers)
    hist_items = hist_res.json()
    if hist_items:
        analysis_id = hist_items[0]["analysisId"] or hist_items[0]["id"]
        # Create report from analysis
        create_res = client.post(
            "/api/v1/reports",
            json={"analysis_id": analysis_id, "title": "Forensic Test Report"},
            headers=headers
        )
        assert create_res.status_code in [200, 201]
        rep = create_res.json()
        rep_id = rep["id"]

        res_rep = client.get(f"/api/v1/reports/{rep_id}", headers=headers)
        assert res_rep.status_code == 200
        assert res_rep.json()["id"] == rep_id

# 8. Error Handling & Security
def test_phase2_error_handling():
    headers = get_auth_headers()
    # Invalid extension
    bad_file = io.BytesIO(b"dummy executable bytes")
    res = client.post(
        "/api/v1/detect/image",
        files={"file": ("test.exe", bad_file, "application/x-msdownload")},
        headers=headers
    )
    assert res.status_code == 400
    err = res.json()
    assert err["detail"]["code"] == "INVALID_FILE"

    # Empty text
    res_txt = client.post("/api/v1/detect/text", json={"text": ""}, headers=headers)
    assert res_txt.status_code in [400, 422]

    # Unauthorized request
    unauth = client.post("/api/v1/detect/text", json={"text": "Unauthenticated test"})
    assert unauth.status_code == 401
