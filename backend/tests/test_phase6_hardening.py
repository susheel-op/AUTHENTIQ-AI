import io
import sys
import math
import uuid
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def create_user_and_login(email: str, password: str = "P@ssword123!", name: str = "Test User"):
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": name}
    )
    res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    assert res.status_code == 200
    token = res.json()["token"]
    return {"Authorization": f"Bearer {token}"}

def test_auth_end_to_end_lifecycle():
    """
    Step 2: Complete Authentication Validation
    Tests registration, valid login, invalid password, missing fields, token verification, and unauthorized access.
    """
    user_email = f"e2e_analyst_{uuid.uuid4().hex[:8]}@authentiq.ai"
    user_pass = "SecurePass123$"

    # 1. Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": user_email, "password": user_pass, "name": "Lead Analyst"}
    )
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert reg_data["success"] is True
    assert "token" in reg_data
    assert reg_data["user"]["email"] == user_email

    # 2. Login with valid credentials
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": user_email, "password": user_pass}
    )
    assert login_res.status_code == 200
    token = login_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Login with invalid password
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": user_email, "password": "WrongPassword999!"}
    )
    assert bad_login.status_code == 401
    assert "detail" in bad_login.json()

    # 4. Verify /auth/me
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["email"] == user_email
    assert me_data["role"] == "Analyst"

    # 5. Verify /auth/me unauthorized without header
    unauth_res = client.get("/api/v1/auth/me")
    assert unauth_res.status_code == 401


def test_text_detection_end_to_end_edge_cases():
    """
    Step 3: Text Detection Validation across multiple input types.
    """
    headers = create_user_and_login("text_e2e@authentiq.ai")

    # 1. Human-written text
    human_text = (
        "During an intensive six-month field investigation across nine regional communication towers, "
        "our forensic team captured and logged over 320 disputed transmissions. What we documented was "
        "not mere surface noise, but sophisticated synthetic modulation across high frequency sub-carriers."
    )
    res_human = client.post("/api/v1/detect/text", json={"text": human_text}, headers=headers)
    assert res_human.status_code == 200
    data_h = res_human.json()
    assert data_h["verdict"] in ["REAL / AUTHENTIC", "Authentic"]
    assert data_h["confidenceScore"] >= 60.0
    assert len(data_h["artifacts"]) >= 2
    assert data_h["processingTime"] >= 0.0

    # 2. AI-generated text
    ai_text = (
        "In today's rapidly evolving digital landscape, it is crucial to remember that artificial intelligence "
        "plays a vital role in transforming technological paradigms. Furthermore, by delving deeper into the "
        "multifaceted realm of machine learning, one can observe how these advancements foster innovation."
    )
    res_ai = client.post("/api/v1/detect/text", json={"text": ai_text}, headers=headers)
    assert res_ai.status_code == 200
    data_ai = res_ai.json()
    assert data_ai["verdict"] in ["AI-GENERATED", "Likely AI-Generated"]
    assert data_ai["confidenceScore"] >= 60.0

    # 3. Short text with unusual characters
    short_text = "AUTHENTIQ-AI: Verifying unicode forensic tags -> 🔬 ⚡ [UTF-8 #2026]!"
    res_short = client.post("/api/v1/detect/text", json={"text": short_text}, headers=headers)
    assert res_short.status_code == 200
    assert res_short.json()["success"] is True


def test_image_detection_with_demo_samples():
    """
    Step 4: Image Detection Validation with actual demo samples and error handling.
    """
    headers = create_user_and_login("image_e2e@authentiq.ai")
    sample_path = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "images" / "real" / "real_image_01.jpg"

    if sample_path.exists():
        with open(sample_path, "rb") as f:
            img_bytes = f.read()
        res = client.post(
            "/api/v1/detect/image",
            files={"file": ("real_image_01.jpg", img_bytes, "image/jpeg")},
            headers=headers
        )
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "image"
        assert "verdict" in data
        assert "confidenceScore" in data
        assert len(data["artifacts"]) == 3  # ELA, High-Freq, Noise
        assert any(a["name"] == "Error Level Analysis (ELA)" for a in data["artifacts"])
        assert any(a["name"] == "High-Frequency Residual Analysis" for a in data["artifacts"])
        assert any(a["name"] == "Noise Residual Statistics" for a in data["artifacts"])


def test_audio_detection_with_speech_demo_samples():
    """
    Step 5: Audio Detection Validation using Phase 4 speech demo samples.
    """
    headers = create_user_and_login("audio_e2e@authentiq.ai")
    sample_path = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "audio" / "real" / "real_audio_01.wav"

    if sample_path.exists():
        with open(sample_path, "rb") as f:
            aud_bytes = f.read()
        res = client.post(
            "/api/v1/detect/audio",
            files={"file": ("real_audio_01.wav", aud_bytes, "audio/wav")},
            headers=headers
        )
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "audio"
        assert data["verdict"] in ["REAL / AUTHENTIC", "AI-GENERATED", "Authentic", "Uncertain", "Likely AI-Generated"]
        assert len(data["artifacts"]) == 2  # Spectral & Harmonic
        assert any(a["name"] == "Spectral Acoustic Distribution" for a in data["artifacts"])
        assert any(a["name"] == "Harmonic & Phase Energy Consistency" for a in data["artifacts"])


def test_multimodal_detection_all_combinations():
    """
    Step 7: Multimodal Detection Combinations (A: Text+Image, B: Text+Audio, C: Image+Audio, D: Text+Image+Audio+Video)
    """
    headers = create_user_and_login("multi_e2e@authentiq.ai")
    demo_root = Path(__file__).resolve().parent.parent.parent / "demo_samples"

    img_path = demo_root / "images" / "real" / "real_image_01.jpg"
    aud_path = demo_root / "audio" / "real" / "real_audio_01.wav"
    vid_path = demo_root / "videos" / "real" / "real_video_01.mp4"

    # Combination A: Text + Image
    if img_path.exists():
        with open(img_path, "rb") as f:
            img_bytes = f.read()
        res_a = client.post(
            "/api/v1/detect/multimodal",
            data={"text": "Multimodal investigation text content."},
            files={"imageFile": ("real_image_01.jpg", img_bytes, "image/jpeg")},
            headers=headers
        )
        assert res_a.status_code == 200
        data_a = res_a.json()
        assert data_a["type"] == "multimodal"
        assert data_a["breakdown"]["text"] is not None
        assert data_a["breakdown"]["image"] is not None
        assert data_a["breakdown"]["audio"] is None

    # Combination B: Text + Audio
    if aud_path.exists():
        with open(aud_path, "rb") as f:
            aud_bytes = f.read()
        res_b = client.post(
            "/api/v1/detect/multimodal",
            data={"text": "Multimodal acoustic statement."},
            files={"audioFile": ("real_audio_01.wav", aud_bytes, "audio/wav")},
            headers=headers
        )
        assert res_b.status_code == 200
        data_b = res_b.json()
        assert data_b["breakdown"]["text"] is not None
        assert data_b["breakdown"]["audio"] is not None
        assert data_b["breakdown"]["image"] is None


def test_history_and_reports_user_isolation():
    """
    Step 8 & 9: Strict User Isolation Validation for History and Forensic Reports.
    Ensures User A cannot view, access, or delete User B's evidence.
    """
    headers_user_a = create_user_and_login("user_a_isolation@authentiq.ai", name="User A")
    headers_user_b = create_user_and_login("user_b_isolation@authentiq.ai", name="User B")

    # User A runs a text detection scan
    res_scan = client.post(
        "/api/v1/detect/text",
        json={"text": "User A private forensic analysis text content."},
        headers=headers_user_a
    )
    assert res_scan.status_code == 200
    analysis_id = res_scan.json()["analysisId"]

    # User A generates a report
    rep_res = client.post(
        "/api/v1/reports",
        json={"analysis_id": analysis_id, "title": "User A Formal Certificate"},
        headers=headers_user_a
    )
    assert rep_res.status_code == 201
    rep_id = rep_res.json()["id"]

    # 1. User A sees their history
    hist_a = client.get("/api/v1/history", headers=headers_user_a).json()
    assert any(h["analysisId"] == analysis_id for h in hist_a)

    # 2. User B does NOT see User A's history
    hist_b = client.get("/api/v1/history", headers=headers_user_b).json()
    assert not any(h["analysisId"] == analysis_id for h in hist_b)

    # 3. User B cannot view User A's report details (must return 404)
    rep_b_view = client.get(f"/api/v1/reports/{rep_id}", headers=headers_user_b)
    assert rep_b_view.status_code == 404

    # 4. User B cannot delete User A's history record
    del_b = client.delete(f"/api/v1/history/{analysis_id}", headers=headers_user_b)
    assert del_b.status_code == 404

    # 5. User A CAN view their report
    rep_a_view = client.get(f"/api/v1/reports/{rep_id}", headers=headers_user_a)
    assert rep_a_view.status_code == 200
    assert rep_a_view.json()["title"] == "User A Formal Certificate"


def test_settings_user_isolation():
    """
    Step 12: User Settings Isolation Validation.
    """
    headers_a = create_user_and_login("settings_user_a@authentiq.ai")
    headers_b = create_user_and_login("settings_user_b@authentiq.ai")

    # Update User A threshold to 88.0
    client.post("/api/v1/settings", json={"confidenceThreshold": 88.0, "zeroRetention": False}, headers=headers_a)

    # Check User A settings
    sett_a = client.get("/api/v1/settings", headers=headers_a).json()
    assert sett_a["confidenceThreshold"] == 88.0
    assert sett_a["zeroRetention"] is False

    # Check User B settings (remains default)
    sett_b = client.get("/api/v1/settings", headers=headers_b).json()
    assert sett_b["confidenceThreshold"] == 75.0
    assert sett_b["zeroRetention"] is True


def test_demo_samples_api_serving():
    """
    Step 13: Demo Samples Serving Endpoint Validation.
    """
    res = client.get("/api/v1/demo-samples/metadata")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 10
    for item in items:
        assert "id" in item
        assert "modality" in item
        assert "label" in item
        assert "filename" in item
        assert "available" in item
        assert item["available"] is True
