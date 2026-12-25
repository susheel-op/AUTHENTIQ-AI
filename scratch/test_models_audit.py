import os
import sys
from pathlib import Path

# Setup paths
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from PIL import Image
from app.config import settings
from app.ml.image_model import ImageModelService
from app.ml.audio_model import AudioModelService
from app.ml.video_model import VideoModelService
from app.ml.text_model import TextModelService

def run_audit_tests():
    print("=" * 60)
    print("AUTHENTIQ AI - AUDIT VERIFICATION TESTS")
    print("=" * 60)

    # 1. IMAGE MODEL AUDIT
    print("\n--- 1. Image Model Audit ---")
    img_model_path = settings.RESOLVED_IMAGE_MODEL_PATH
    print(f"Image Model Path: {img_model_path}")
    print(f"Exists: {os.path.exists(img_model_path)}")
    
    img_service = ImageModelService(img_model_path, device="cpu")
    print(f"ImageModelService loaded: {img_service.is_loaded}")
    
    # Test on real image
    demo_dir = Path(__file__).resolve().parent.parent / "demo_samples"
    real_img = demo_dir / "images" / "real" / "real_image_01.jpg"
    fake_img = demo_dir / "images" / "fake" / "fake_image_01.png"
    
    if real_img.exists():
        im_real = Image.open(real_img)
        prob_real = img_service.predict(im_real)
        print(f"Prediction on real_image_01.jpg (Fake Prob): {prob_real:.4f} ({prob_real*100:.1f}%)")
        
    if fake_img.exists():
        im_fake = Image.open(fake_img)
        prob_fake = img_service.predict(im_fake)
        print(f"Prediction on fake_image_01.png (Fake Prob): {prob_fake:.4f} ({prob_fake*100:.1f}%)")

    # Test on unseen synthetic image (random image)
    unseen_img = Image.new("RGB", (300, 300), color=(200, 100, 50))
    prob_unseen = img_service.predict(unseen_img)
    print(f"Prediction on unseen test image (Fake Prob): {prob_unseen:.4f} ({prob_unseen*100:.1f}%)")

    # 2. AUDIO MODEL AUDIT
    print("\n--- 2. Audio Model Audit ---")
    aud_model_path = settings.RESOLVED_AUDIO_MODEL_PATH
    aud_scaler_path = settings.RESOLVED_AUDIO_SCALER_PATH
    print(f"Audio Model Path: {aud_model_path} (Exists: {os.path.exists(aud_model_path)})")
    print(f"Audio Scaler Path: {aud_scaler_path} (Exists: {os.path.exists(aud_scaler_path)})")
    
    aud_service = AudioModelService(aud_model_path, aud_scaler_path, device="cpu")
    print(f"AudioModelService loaded: {aud_service.is_loaded}")
    print(f"Scaler loaded: {aud_service.scaler is not None}")
    if aud_service.scaler is not None:
        print(f"Scaler n_features_in_: {getattr(aud_service.scaler, 'n_features_in_', 'N/A')}")
        print(f"Scaler mean length: {len(aud_service.scaler.mean_)}")

    real_aud = demo_dir / "audio" / "real" / "real_audio_01.wav"
    fake_aud = demo_dir / "audio" / "fake" / "fake_audio_01.wav"
    
    if real_aud.exists():
        aud_prob_real, metrics_r = aud_service.predict_with_forensics(str(real_aud))
        print(f"Prediction on real_audio_01.wav (Fake Prob): {aud_prob_real:.4f} ({aud_prob_real*100:.1f}%)")
        print(f"  Acoustic metrics: centroid={metrics_r['spectral']['centroid_hz']}Hz, rolloff={metrics_r['spectral']['rolloff_hz']}Hz")

    if fake_aud.exists():
        aud_prob_fake, metrics_f = aud_service.predict_with_forensics(str(fake_aud))
        print(f"Prediction on fake_audio_01.wav (Fake Prob): {aud_prob_fake:.4f} ({aud_prob_fake*100:.1f}%)")
        print(f"  Acoustic metrics: centroid={metrics_f['spectral']['centroid_hz']}Hz, rolloff={metrics_f['spectral']['rolloff_hz']}Hz")

    # 3. VIDEO MODEL AUDIT
    print("\n--- 3. Video Model Audit ---")
    vid_service = VideoModelService(img_service, num_samples=16)
    print(f"VideoModelService loaded: {vid_service.is_loaded}")
    real_vid = demo_dir / "video" / "real" / "real_video_01.mp4"
    fake_vid = demo_dir / "video" / "fake" / "fake_video_01.mp4"
    if real_vid.exists():
        vid_res_r = vid_service.predict(str(real_vid))
        print(f"Prediction on real_video_01.mp4: fake_prob={vid_res_r['fake_prob']:.4f}, drift={vid_res_r['temporal_drift']}%, frames={vid_res_r['sampled_frames']}")
    if fake_vid.exists():
        vid_res_f = vid_service.predict(str(fake_vid))
        print(f"Prediction on fake_video_01.mp4: fake_prob={vid_res_f['fake_prob']:.4f}, drift={vid_res_f['temporal_drift']}%, frames={vid_res_f['sampled_frames']}")

    # 4. TEXT MODEL AUDIT
    print("\n--- 4. Text Model Audit ---")
    txt_service = TextModelService()
    print(f"TextModelService loaded: {txt_service.is_loaded}")
    sample_human = "The historic library was founded in 1842 by local merchants and educators to support the growing regional scholarship."
    sample_ai = "In today's fast-paced digital landscape, it is crucial to remember that artificial intelligence plays a vital role as a testament to transformative human innovation."
    res_human = txt_service.predict(sample_human)
    res_ai = txt_service.predict(sample_ai)
    print(f"Human text -> fake_prob: {res_human['fake_prob']:.4f} ({res_human['fake_prob']*100:.1f}%), entropy: {res_human['entropy_score']}")
    print(f"AI text    -> fake_prob: {res_ai['fake_prob']:.4f} ({res_ai['fake_prob']*100:.1f}%), markers: {res_ai['markers_found']}")

    print("\nAudit tests completed successfully.")

if __name__ == "__main__":
    run_audit_tests()
