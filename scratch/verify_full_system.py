"""
AUTHENTIQ AI - Full System E2E Runtime & Forensics Pipeline Verification
Executes comprehensive validation across all 5 detection engines, authentication,
forensic artifacts, database persistence, and cryptographic reporting.
"""

import sys
import time
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from fastapi.testclient import TestClient
from app.main import app
from app.ml.model_manager import model_manager
from app.models.database import Base, engine

def run_full_system_verification():
    print("=" * 80)
    print("AUTHENTIQ AI - COMPLETE END-TO-END SYSTEM RUNTIME VERIFICATION")
    print("=" * 80)

    # 1. Initialize Lifespan & ML Services
    print("\n[STEP 1] Initializing Database & ML Services...")
    Base.metadata.create_all(bind=engine)
    model_manager.initialize()
    print("  -> Database tables initialized.")
    print("  -> ModelManager initialized across all 5 engines.")

    client = TestClient(app)

    # 2. System Health & Readiness Verification
    print("\n[STEP 2] Verifying /health & /system/status Endpoints...")
    health_res = client.get("/api/v1/health")
    assert health_res.status_code == 200, f"Health check failed: {health_res.text}"
    health_data = health_res.json()
    print(f"  -> Health Status: {health_data['status'].upper()} (Score: {health_data['healthScore']}%)")
    print(f"  -> Ready Engines: {health_data['readyEngines']}/{health_data['totalEngines']} Operational")
    print(f"  -> Device:        {health_data['device']}")
    assert health_data["healthScore"] == 100.0, f"Expected 100% health score, got {health_data['healthScore']}"

    # 3. Authentication Flow Verification
    print("\n[STEP 3] Verifying User Authentication Lifecycle...")
    test_user_email = f"lead_forensic_{int(time.time())}@authentiq.ai"
    test_user_pass = "ForensicSecure2026!"
    test_user_name = "Dr. Elena Rostova"

    # Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={"email": test_user_email, "password": test_user_pass, "name": test_user_name}
    )
    assert reg_res.status_code == 200, f"Registration failed: {reg_res.text}"
    print(f"  -> User registered successfully: {test_user_email}")

    # Login
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": test_user_email, "password": test_user_pass}
    )
    assert login_res.status_code == 200, f"Login failed: {login_res.text}"
    auth_data = login_res.json()
    token = auth_data["token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"  -> JWT Access Token acquired: {token[:25]}... (Role: {auth_data['user']['role']})")

    # Protected route check (/auth/me)
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == test_user_email
    print("  -> Authenticated session verified on /auth/me.")

    # 4. Text Forensics Verification
    print("\n[STEP 4] Verifying Text Forensics & Stylometric Pipeline...")
    real_text = "The quick brown fox jumps over the lazy dog. Extensive archaeological investigations reveal layered stratigraphy across ancient settlement boundaries."
    fake_text = "It is crucial to remember that this groundbreaking innovation stands as a testament to the transformative power of modern neural architectures, delving deeper into human creativity."

    txt_real_res = client.post("/api/v1/detect/text", json={"text": real_text}, headers=headers)
    assert txt_real_res.status_code == 200
    r_data = txt_real_res.json()
    print(f"  -> Authentic Text: Verdict = {r_data['verdict']} | Fake Prob = {r_data['confidenceScore']:.1f}%")

    txt_fake_res = client.post("/api/v1/detect/text", json={"text": fake_text}, headers=headers)
    assert txt_fake_res.status_code == 200
    f_data = txt_fake_res.json()
    print(f"  -> Synthetic Text: Verdict = {f_data['verdict']} | Fake Prob = {f_data['confidenceScore']:.1f}%")
    assert f_data['confidenceScore'] > r_data['confidenceScore'], "Synthetic text score must exceed authentic text score"

    # 5. Image Forensics Verification
    print("\n[STEP 5] Verifying Image Forensics Pipeline (EfficientNetV2-S)...")
    demo_dir = Path(__file__).resolve().parent.parent / "demo_samples"
    real_img_path = demo_dir / "images" / "real" / "real_image_01.jpg"
    fake_img_path = demo_dir / "images" / "fake" / "fake_image_01.png"

    assert real_img_path.exists(), f"Missing sample: {real_img_path}"
    with open(real_img_path, "rb") as f:
        img_res = client.post(
            "/api/v1/detect/image",
            files={"file": ("real_image_01.jpg", f, "image/jpeg")},
            headers=headers
        )
    assert img_res.status_code == 200
    img_data = img_res.json()
    print(f"  -> Real Image: Verdict = {img_data['verdict']} | Score = {img_data['confidenceScore']:.1f}% | SHA256 = {img_data['fileHash'][:20]}...")
    print(f"  -> Artifacts generated: {[a['name'] for a in img_data.get('artifacts', [])]}")
    assert len(img_data.get('artifacts', [])) >= 2, "Expected ELA and Grad-CAM forensic artifacts"

    # 6. Audio Forensics Verification
    print("\n[STEP 6] Verifying Audio Forensics Pipeline (AudioMLP + Librosa)...")
    real_aud_path = demo_dir / "audio" / "real" / "real_audio_01.wav"
    assert real_aud_path.exists(), f"Missing sample: {real_aud_path}"
    with open(real_aud_path, "rb") as f:
        aud_res = client.post(
            "/api/v1/detect/audio",
            files={"file": ("real_audio_01.wav", f, "audio/wav")},
            headers=headers
        )
    assert aud_res.status_code == 200
    aud_data = aud_res.json()
    print(f"  -> Real Audio: Verdict = {aud_data['verdict']} | Score = {aud_data['confidenceScore']:.1f}% | SHA256 = {aud_data['fileHash'][:20]}...")
    print(f"  -> Audio Metrics: {list(aud_data.get('metrics', {}).keys())}")

    # 7. Video Forensics Verification
    print("\n[STEP 7] Verifying Video Forensics Pipeline (Uniform Sampler + Frame Pipeline)...")
    real_vid_path = demo_dir / "video" / "real" / "real_video_01.mp4"
    if not real_vid_path.exists():
        real_vid_path = demo_dir / "videos" / "real" / "real_video_01.mp4"
    assert real_vid_path.exists(), f"Missing sample: {real_vid_path}"
    with open(real_vid_path, "rb") as f:
        vid_res = client.post(
            "/api/v1/detect/video",
            files={"file": ("real_video_01.mp4", f, "video/mp4")},
            headers=headers
        )
    assert vid_res.status_code == 200
    vid_data = vid_res.json()
    print(f"  -> Real Video: Verdict = {vid_data['verdict']} | Score = {vid_data['confidenceScore']:.1f}% | Frames Analyzed = {vid_data.get('metrics', {}).get('analyzedFrames')}")

    # 8. Multimodal Fusion Verification
    print("\n[STEP 8] Verifying Multimodal Dynamic Fusion Engine...")
    with open(real_img_path, "rb") as img_f:
        multi_res = client.post(
            "/api/v1/detect/multimodal",
            data={"text": "Authentic accompanying forensic field notes."},
            files={"imageFile": ("field_photo.jpg", img_f, "image/jpeg")},
            headers=headers
        )
    assert multi_res.status_code == 200
    multi_data = multi_res.json()
    print(f"  -> Multimodal Fusion: Verdict = {multi_data['verdict']} | Fused Score = {multi_data['confidenceScore']:.1f}%")
    print(f"  -> Modality Breakdown: {multi_data.get('modalityScores')}")

    # 9. Cryptographic Report Generation Verification
    print("\n[STEP 9] Verifying Forensic Report Generation & Cryptographic SHA-256 Integrity...")
    analysis_id = img_data["analysisId"]
    rep_res = client.post(
        "/api/v1/reports",
        json={"analysis_id": analysis_id},
        headers=headers
    )
    assert rep_res.status_code in [200, 201]
    rep_data = rep_res.json()
    print(f"  -> Generated Report ID: {rep_data['id']}")
    print(f"  -> Report Number:       {rep_data['reportNumber']}")
    print(f"  -> Cryptographic Hash:  {rep_data['fileHash']}")
    assert rep_data["fileHash"] == img_data["fileHash"], "Report hash must match original analysis hash exactly!"
    assert rep_data["verdict"] == img_data["verdict"], "Report verdict must match original analysis verdict exactly!"

    print("\n" + "=" * 80)
    print(">>> ALL 9 VERIFICATION PHASES COMPLETED WITH 100% PASS RATE! <<<")
    print("=" * 80)

if __name__ == "__main__":
    run_full_system_verification()
