import sys
from pathlib import Path

# Add backend directory to sys.path regardless of execution location
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register_and_login_success():
    email = "analyst_test@authentiq.ai"
    password = "securePassword123!"

    # 1. Register new user
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "name": "Dr. Forensics Analyst"}
    )
    assert reg_resp.status_code in [200, 400] # 400 if already exists in test run
    
    # 2. Login with registered credentials
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "token" in data
    assert data["user"]["email"] == email

    # 3. Authenticate /auth/me with valid Bearer token
    token = data["token"]
    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    me_data = me_resp.json()
    assert me_data["email"] == email

def test_login_invalid_password():
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst_test@authentiq.ai", "password": "wrong_password_999"}
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"]["code"] == "INVALID_CREDENTIALS"

def test_login_missing_fields():
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "", "password": "password123"}
    )
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["code"] == "INVALID_CREDENTIALS"

def test_google_auth_missing_payload():
    response = client.post(
        "/api/v1/auth/google",
        json={}
    )
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["code"] == "INVALID_CREDENTIAL"

def test_google_auth_invalid_id_token():
    response = client.post(
        "/api/v1/auth/google",
        json={"credential": "invalid_fake_jwt_token"}
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"]["code"] == "INVALID_GOOGLE_TOKEN"

def test_google_auth_invalid_access_token():
    response = client.post(
        "/api/v1/auth/google",
        json={"access_token": "ya29.invalid_sample_access_token"}
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"]["code"] == "INVALID_GOOGLE_TOKEN"

@patch("app.api.routes.auth.verify_google_access_token")
def test_google_auth_success_flow(mock_verify):
    mock_verify.return_value = {
        "sub": "google-user-123456789",
        "email": "verified.user@gmail.com",
        "name": "Verified User",
        "picture": "https://lh3.googleusercontent.com/a/sample-avatar",
        "email_verified": True
    }
    
    response = client.post(
        "/api/v1/auth/google",
        json={"access_token": "mock_valid_google_token"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "token" in data
    assert "access_token" in data
    assert data["user"]["email"] == "verified.user@gmail.com"
    assert data["user"]["name"] == "Verified User"
    assert data["user"]["google_sub"] == "google-user-123456789"
    assert data["user"]["picture"] == "https://lh3.googleusercontent.com/a/sample-avatar"

@patch("app.api.routes.auth.verify_google_id_token")
def test_firebase_id_token_success_flow(mock_verify):
    mock_verify.return_value = {
        "sub": "firebase-google-uid-998877",
        "email": "firebase.google.user@gmail.com",
        "name": "Firebase Google Analyst",
        "picture": "https://lh3.googleusercontent.com/a/firebase-avatar",
        "email_verified": True
    }

    response = client.post(
        "/api/v1/auth/google",
        json={"credential": "mock_firebase_id_token_jwt"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "token" in data
    assert data["user"]["email"] == "firebase.google.user@gmail.com"
    assert data["user"]["name"] == "Firebase Google Analyst"
    assert data["user"]["google_sub"] == "firebase-google-uid-998877"

    # Test /auth/me with the issued token
    token = data["token"]
    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    me_data = me_resp.json()
    assert me_data["email"] == "firebase.google.user@gmail.com"
    assert me_data["name"] == "Firebase Google Analyst"

def test_auth_me_unauthorized():
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
