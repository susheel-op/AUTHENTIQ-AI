import io
import sys
from pathlib import Path

# Add backend directory to sys.path regardless of execution location
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_test_auth_headers():
    email = "api_tester@authentiq.ai"
    password = "testerPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "API Tester"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}

def create_valid_png_bytes():
    img = Image.new("RGB", (224, 224), color=(255, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "AUTHENTIQ AI Backend"

def test_system_status_endpoint():
    response = client.get("/api/v1/system/status")
    assert response.status_code == 200
    data = response.json()
    assert "overallHealthScore" in data
    assert "engines" in data
    assert len(data["engines"]) == 5

def test_detect_text_unauthorized():
    response = client.post(
        "/api/v1/detect/text",
        json={"text": "This is a sample text without auth token."}
    )
    assert response.status_code == 401

def test_detect_text_valid():
    headers = get_test_auth_headers()
    response = client.post(
        "/api/v1/detect/text",
        json={"text": "This is a sample text for testing deepfake detection."},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["type"] == "text"
    assert "analysisId" in data
    assert "verdict" in data
    assert "confidenceScore" in data

def test_detect_text_human_authentic():
    headers = get_test_auth_headers()
    human_text = (
        "In recent months, investigative journalists and digital forensics laboratories have documented "
        "an unprecedented surge in state-sponsored disinformation campaigns utilizing synthetic audiovisual artifacts. "
        "During an in-depth six-month investigation across seven regional broadcasting networks, our team analyzed over 450 disputed transmissions. "
        "What we discovered was not merely crude face swapping, but sophisticated latent diffusion pipeline manipulations."
    )
    response = client.post(
        "/api/v1/detect/text",
        json={"text": human_text},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["verdict"] in ["REAL / AUTHENTIC", "Authentic"]
    assert data["confidenceScore"] >= 60.0
    assert len(data["artifacts"]) >= 2

def test_detect_text_ai_generated():
    headers = get_test_auth_headers()
    ai_text = (
        "In today's fast-paced digital landscape, artificial intelligence is revolutionizing the way we perceive reality and interact with technology. "
        "It is important to remember that as AI continues to evolve at an unprecedented pace, both opportunities and challenges emerge across various sectors. "
        "First and foremost, generative AI models allow creators to produce stunning content. Furthermore, these technological advancements have democratized creation. "
        "However, it is crucial to recognize that with great power comes great responsibility. "
        "In conclusion, by embracing innovation while remaining vigilant, society can harness the true potential of AI while safeguarding the truth."
    )
    response = client.post(
        "/api/v1/detect/text",
        json={"text": ai_text},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["verdict"] in ["AI-GENERATED", "Likely AI-Generated"]
    assert data["confidenceScore"] >= 75.0
    assert any("AI Discourse Markers" in a["name"] for a in data["artifacts"])

def test_detect_text_short_and_long():
    headers = get_test_auth_headers()
    # 1. Very short text
    res_short = client.post(
        "/api/v1/detect/text",
        json={"text": "Meeting at 3pm tomorrow."},
        headers=headers
    )
    assert res_short.status_code == 200
    assert res_short.json()["success"] is True

    # 2. Long text
    long_text = "Natural human discourse features varied syntax. " * 50
    res_long = client.post(
        "/api/v1/detect/text",
        json={"text": long_text},
        headers=headers
    )
    assert res_long.status_code == 200
    assert res_long.json()["success"] is True

def test_detect_text_empty():
    headers = get_test_auth_headers()
    response = client.post(
        "/api/v1/detect/text",
        json={"text": ""},
        headers=headers
    )
    assert response.status_code in [400, 422]

def test_detect_image_upload():
    headers = get_test_auth_headers()
    png_bytes = create_valid_png_bytes()
    response = client.post(
        "/api/v1/detect/image",
        files={"file": ("test.png", io.BytesIO(png_bytes), "image/png")},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["type"] == "image"
    assert "analysisId" in data
    assert data["breakdown"]["image"] > 0

def test_history_list():
    headers = get_test_auth_headers()
    response = client.get("/api/v1/history", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_reports_list():
    headers = get_test_auth_headers()
    response = client.get("/api/v1/reports", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
