import httpx
import json

def test_pipeline_integrity():
    client = httpx.Client(timeout=30.0)

    # 1. Login
    auth_res = client.post(
        'http://127.0.0.1:8000/api/v1/auth/login',
        json={'email': 'analyst_test@authentiq.ai', 'password': 'securePassword123!'}
    )
    assert auth_res.status_code == 200, f"Login failed: {auth_res.text}"
    token = auth_res.json()['token']
    headers = {'Authorization': f'Bearer {token}'}

    from pathlib import Path
    cand_path = Path(__file__).resolve().parent.parent.parent / "demo_samples" / "images" / "real" / "real_image_01.jpg"
    if not cand_path.exists():
        cand_path = Path(__file__).resolve().parent.parent / "demo_samples" / "images" / "real" / "real_image_01.jpg"

    # 2. Upload and Analyze Image
    with open(cand_path, 'rb') as f:
        detect_res = client.post(
            'http://127.0.0.1:8000/api/v1/detect/image',
            files={'file': ('real_image_01.jpg', f, 'image/jpeg')},
            headers=headers
        )
        assert detect_res.status_code == 200, f"Detect failed: {detect_res.text}"
        det = detect_res.json()

    print('=== 1. ANALYSIS RESULT ===')
    print('Analysis ID:', det['analysisId'])
    print('Verdict:', det['verdict'])
    print('Confidence Score:', det['confidenceScore'])
    print('File Hash (SHA-256):', det['fileHash'])
    print('Artifacts Count:', len(det.get('artifacts', []) or []))

    # 3. Create Report from Analysis
    rep_res = client.post(
        'http://127.0.0.1:8000/api/v1/reports',
        json={'analysis_id': det['analysisId']},
        headers=headers
    )
    assert rep_res.status_code in [200, 201], f"Report create failed: {rep_res.text}"
    rep = rep_res.json()

    print('\n=== 2. GENERATED REPORT ===')
    print('Report ID:', rep['id'])
    print('Report Number:', rep['reportNumber'])
    print('Linked Analysis ID:', rep['analysisId'])
    print('Report Verdict:', rep['verdict'])
    print('Report Confidence Score:', rep['confidenceScore'])
    print('Report File Hash:', rep['fileHash'])
    print('Report Artifacts Count:', len(rep.get('artifacts', []) or []))

    # 4. Strict Exact Match Integrity Assertions
    assert rep['analysisId'] == det['analysisId'], f"Mismatch analysisId: {rep['analysisId']} != {det['analysisId']}"
    assert rep['verdict'] == det['verdict'], f"Mismatch verdict: {rep['verdict']} != {det['verdict']}"
    assert rep['confidenceScore'] == det['confidenceScore'], f"Mismatch confidenceScore: {rep['confidenceScore']} != {det['confidenceScore']}"
    assert rep['fileHash'] == det['fileHash'], f"Mismatch fileHash: {rep['fileHash']} != {det['fileHash']}"
    assert rep['fileHash'].startswith("sha256:"), f"Expected sha256: prefix: {rep['fileHash']}"
    raw_hash = rep['fileHash'].replace("sha256:", "")
    assert len(raw_hash) == 64, f"Invalid SHA-256 hash length: {len(raw_hash)}"
    assert not raw_hash.startswith("rep-"), "File hash must be genuine SHA256, not random UUID"

    if det.get('artifacts'):
        assert len(rep['artifacts']) == len(det['artifacts']), 'Artifacts count mismatch'
        assert rep['artifacts'][0]['name'] == det['artifacts'][0]['name'], 'Artifact name mismatch'
        assert rep['artifacts'][0]['anomalyScore'] == det['artifacts'][0]['anomalyScore'], 'Artifact anomalyScore mismatch'

    print('\n>>> PIPELINE DATA INTEGRITY 100% VERIFIED!')

if __name__ == '__main__':
    test_pipeline_integrity()
