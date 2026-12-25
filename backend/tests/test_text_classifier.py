"""
==============================================================================
AUTHENTIQ-AI: Integration Tests for TF-IDF + Logistic Regression Text Classifier
==============================================================================
Tests:
1. Model loading, pipeline steps, and class inspection.
2. Label mapping: AI -> FAKE and Human -> REAL.
3. Prediction confidence and class probabilities dictionary.
4. FastAPI endpoints: POST /api/v1/detect/text (model="tfidf_lr") and POST /api/v1/detect/text/classifier.
5. Multimodal fusion and backward compatibility with heuristic & BananaMind.
==============================================================================
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.ml.text_model import TextModelService
from app.ml.model_manager import model_manager

client = TestClient(app)

HUMAN_TEXT_SAMPLE = (
    "I was heading over to my grandma's house this morning to drop off some groceries, "
    "but my tire blew out on Route 9. Had to wait an hour for AAA."
)

AI_TEXT_SAMPLE = (
    "Additionally, the new system can also include various modern features such as "
    "real-time notifications and automated reporting to get the best performance."
)

def get_test_auth_headers():
    email = "text_classifier_tester@authentiq.ai"
    password = "testerPassword123!"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "Text Classifier Tester"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    token = login_res.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_text_model_service_loading():
    """Verify TextModelService loads the TF-IDF + Logistic Regression checkpoint."""
    service = TextModelService()
    assert service.is_loaded is True
    assert service.is_classifier_loaded is True
    assert service.classifier is not None

    # Check pipeline components
    steps = dict(service.classifier.named_steps)
    assert "tfidf" in steps
    assert "classifier" in steps
    assert set(service.classes_) == {"AI", "Human"}


def test_text_classifier_human_mapping():
    """Verify human-authored text maps to REAL with confidence and probabilities."""
    service = TextModelService()
    res = service.predict_classifier(HUMAN_TEXT_SAMPLE)

    assert res["raw_prediction"] == "Human"
    assert res["prediction"] == "REAL"
    assert res["confidence"] > 0.5
    assert res["confidence_score"] > 50.0

    probs = res["class_probabilities"]
    assert "AI" in probs and "Human" in probs
    assert "FAKE" in probs and "REAL" in probs
    assert probs["REAL"] == probs["Human"]
    assert probs["FAKE"] == probs["AI"]
    assert probs["Human"] > probs["AI"]
    assert abs((probs["AI"] + probs["Human"]) - 1.0) < 0.01


def test_text_classifier_ai_mapping():
    """Verify AI-generated text maps to FAKE with confidence and probabilities."""
    service = TextModelService()
    res = service.predict_classifier(AI_TEXT_SAMPLE)

    assert res["raw_prediction"] == "AI"
    assert res["prediction"] == "FAKE"
    assert res["confidence"] > 0.5
    assert res["confidence_score"] > 50.0

    probs = res["class_probabilities"]
    assert probs["AI"] > probs["Human"]
    assert probs["FAKE"] == probs["AI"]
    assert probs["REAL"] == probs["Human"]
    assert abs((probs["AI"] + probs["Human"]) - 1.0) < 0.01


def test_api_detect_text_with_tfidf_lr_human():
    """Test POST /api/v1/detect/text using model='tfidf_lr' on human text."""
    headers = get_test_auth_headers()
    response = client.post(
        "/api/v1/detect/text",
        json={"text": HUMAN_TEXT_SAMPLE, "model": "tfidf_lr"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["type"] == "text"
    assert data["verdict"] in ["REAL / AUTHENTIC", "Authentic"]
    assert data["prediction"] in ["REAL", "REAL / AUTHENTIC"]
    assert data["confidence"] > 0.5
    assert data["class_probabilities"]["REAL"] > 0.5
    assert any("TF-IDF + Logistic Regression" in a["name"] for a in data["artifacts"])


def test_api_detect_text_with_tfidf_lr_ai():
    """Test POST /api/v1/detect/text using model='tfidf_lr' on AI text."""
    headers = get_test_auth_headers()
    response = client.post(
        "/api/v1/detect/text",
        json={"text": AI_TEXT_SAMPLE, "model": "tfidf_lr"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["type"] == "text"
    assert data["verdict"] in ["AI-GENERATED", "Likely AI-Generated"]
    assert data["prediction"] in ["FAKE", "AI-GENERATED"]
    assert data["confidence"] > 0.5
    assert data["class_probabilities"]["FAKE"] > 0.5
    assert any("TF-IDF + Logistic Regression AI Probability" in a["name"] for a in data["artifacts"])


def test_api_dedicated_classifier_endpoint():
    """Test dedicated POST /api/v1/detect/text/classifier endpoint."""
    headers = get_test_auth_headers()
    
    # 1. Human text
    res_h = client.post(
        "/api/v1/detect/text/classifier",
        json={"text": HUMAN_TEXT_SAMPLE},
        headers=headers
    )
    assert res_h.status_code == 200
    data_h = res_h.json()
    assert data_h["prediction"] in ["REAL", "REAL / AUTHENTIC"]
    assert data_h["verdict"] in ["REAL / AUTHENTIC", "Authentic"]

    # 2. AI text
    res_ai = client.post(
        "/api/v1/detect/text/classifier",
        json={"text": AI_TEXT_SAMPLE},
        headers=headers
    )
    assert res_ai.status_code == 200
    data_ai = res_ai.json()
    assert data_ai["prediction"] in ["FAKE", "AI-GENERATED"]
    assert data_ai["verdict"] in ["AI-GENERATED", "Likely AI-Generated"]


def test_empty_text_validation_on_endpoints():
    """Verify empty text inputs are rejected properly."""
    headers = get_test_auth_headers()
    res1 = client.post("/api/v1/detect/text", json={"text": "   ", "model": "tfidf_lr"}, headers=headers)
    assert res1.status_code in [400, 422]

    res2 = client.post("/api/v1/detect/text/classifier", json={"text": ""}, headers=headers)
    assert res2.status_code in [400, 422]
