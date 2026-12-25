import io
import sys
import math
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app
from app.ml.model_manager import model_manager

client = TestClient(app)

def get_test_auth_headers():
    email = "phase5_health_tester@authentiq.ai"
    password = "testerPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "Health Tester"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint_dynamic_schema():
    """
    Verifies /health endpoint returns genuine dynamic engine health data.
    """
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()

    assert "status" in data
    assert "healthScore" in data
    assert "readyEngines" in data
    assert "totalEngines" in data
    assert "engines" in data
    assert "timestamp" in data

    assert data["totalEngines"] == 5
    assert isinstance(data["healthScore"], (int, float))
    assert 0.0 <= data["healthScore"] <= 100.0

    expected_engines = {"text", "image", "audio", "video", "fusion"}
    assert set(data["engines"].keys()) == expected_engines

    for eng_key, eng_data in data["engines"].items():
        assert "name" in eng_data
        assert "ready" in eng_data
        assert isinstance(eng_data["ready"], bool)
        assert "status" in eng_data
        assert eng_data["status"] in ["operational", "degraded", "unhealthy"]
        assert "modelName" in eng_data
        assert "type" in eng_data
        assert "latencyMs" in eng_data

        # Latency must be numeric, finite, and >= 0 if present
        if eng_data["latencyMs"] is not None:
            assert isinstance(eng_data["latencyMs"], (int, float))
            assert math.isfinite(eng_data["latencyMs"])
            assert eng_data["latencyMs"] >= 0


def test_system_status_dynamic_metrics():
    """
    Verifies /system/status endpoint returns correct SystemOverviewData schema with dynamic latency and health.
    """
    response = client.get("/api/v1/system/status")
    assert response.status_code == 200
    data = response.json()

    assert "overallHealthScore" in data
    assert "healthStatusText" in data
    assert "engines" in data
    assert len(data["engines"]) == 5

    for engine in data["engines"]:
        assert engine["status"] in ["operational", "degraded", "pending"]
        assert "latency" in engine
        assert "version" in engine
        assert "type" in engine


def test_dynamic_health_degradation_on_engine_failure():
    """
    Simulates an engine becoming unavailable and verifies the health status dynamically reflects degraded state.
    Ensures the system NEVER reports 100% or 'healthy' when an engine is offline.
    """
    original_loaded = model_manager.image_service.is_loaded
    try:
        # Simulate image model failure
        model_manager.image_service.is_loaded = False
        
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()

        assert data["engines"]["image"]["ready"] is False
        assert data["engines"]["image"]["status"] == "degraded"
        assert data["status"] == "degraded"
        assert data["readyEngines"] < 5
        assert data["healthScore"] < 100.0
        assert data["healthScore"] == round((data["readyEngines"] / 5) * 100.0, 1)

        # Check /system/status as well
        sys_res = client.get("/api/v1/system/status")
        assert sys_res.status_code == 200
        sys_data = sys_res.json()
        assert sys_data["overallHealthScore"] < 100.0
        img_item = next(e for e in sys_data["engines"] if e["id"] == "engine-image")
        assert img_item["status"] == "degraded"

    finally:
        # Restore normal operational state
        model_manager.image_service.is_loaded = original_loaded


def test_runtime_latency_recording_after_inferences():
    """
    Executes actual inferences across modalities and verifies live latency metrics are updated in ModelManager.
    """
    headers = get_test_auth_headers()

    # 1. Text inference
    text_res = client.post(
        "/api/v1/detect/text",
        json={"text": "Authentiq AI dynamic health benchmark sample text verification."},
        headers=headers
    )
    assert text_res.status_code == 200
    txt_lat = model_manager.get_engine_latency("text")
    assert txt_lat is not None
    assert txt_lat >= 0.0

    # 2. Image inference
    img = Image.new("RGB", (224, 224), color=(30, 90, 150))
    img_buf = io.BytesIO()
    img.save(img_buf, format="PNG")
    img_buf.seek(0)

    img_res = client.post(
        "/api/v1/detect/image",
        files={"file": ("bench_test.png", img_buf.getvalue(), "image/png")},
        headers=headers
    )
    assert img_res.status_code == 200
    img_lat = model_manager.get_engine_latency("image")
    assert img_lat is not None
    assert img_lat >= 0.0

    # 3. Multimodal fusion inference
    img_buf.seek(0)
    multi_res = client.post(
        "/api/v1/detect/multimodal",
        data={"text": "Multimodal test snippet."},
        files={"imageFile": ("bench_test.png", img_buf.getvalue(), "image/png")},
        headers=headers
    )
    assert multi_res.status_code == 200
    fus_lat = model_manager.get_engine_latency("fusion")
    assert fus_lat is not None
    assert fus_lat >= 0.0
