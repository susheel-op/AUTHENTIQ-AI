import sys
import time
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from PIL import Image
from app.ml.model_manager import model_manager
from app.services.fusion_service import fusion_engine

def main():
    print("====================================================================")
    print("AUTHENTIQ AI - PHASE 5 RUNTIME HEALTH & LATENCY VALIDATION")
    print("====================================================================")
    
    # 1. Inspect initial status
    status = model_manager.get_detailed_status()
    print(f"Overall Status: {status['status']}")
    print(f"Health Score:   {status['healthScore']}% ({status['readyEngines']}/{status['totalEngines']} ready)")
    print(f"Device:         {status['device']}")
    print(f"Timestamp:      {status['timestamp']}")
    print("Engines initial:")
    for eng_name, eng_info in status["engines"].items():
        print(f"  [{eng_name.upper()}] ready: {eng_info['ready']} | latency: {eng_info['latencyMs']} ms | model: {eng_info['modelName']}")

    # 2. Run Text Inference
    t0 = time.perf_counter()
    txt_res = model_manager.text_service.predict("This is an authentic forensic statement evaluated for stylometric patterns.")
    t_txt_ms = (time.perf_counter() - t0) * 1000.0
    model_manager.record_latency("text", t_txt_ms)
    print(f"\n[TEXT INFERENCE] Latency: {t_txt_ms:.2f} ms | Fake Prob: {txt_res.get('fake_prob') * 100:.1f}%")

    # 3. Run Image Inference (Real Sample)
    img_sample = Path(__file__).resolve().parent.parent / "demo_samples" / "images" / "real" / "real_image_01.jpg"
    if img_sample.exists():
        img = Image.open(img_sample)
        t0 = time.perf_counter()
        img_prob = model_manager.image_service.predict(img) * 100.0
        t_img_ms = (time.perf_counter() - t0) * 1000.0
        model_manager.record_latency("image", t_img_ms)
        print(f"[IMAGE INFERENCE] Latency: {t_img_ms:.2f} ms | Fake Prob: {img_prob:.1f}% | File: {img_sample.name}")
    else:
        print(f"[IMAGE INFERENCE] Sample not found at: {img_sample}")

    # 4. Run Audio Inference (Real Sample)
    aud_sample = Path(__file__).resolve().parent.parent / "demo_samples" / "audio" / "real" / "real_audio_01.wav"
    if aud_sample.exists():
        t0 = time.perf_counter()
        aud_prob, forensic_data = model_manager.audio_service.predict_with_forensics(str(aud_sample))
        t_aud_ms = (time.perf_counter() - t0) * 1000.0
        model_manager.record_latency("audio", t_aud_ms)
        print(f"[AUDIO INFERENCE] Latency: {t_aud_ms:.2f} ms | Fake Prob: {aud_prob * 100:.1f}% | File: {aud_sample.name}")
    else:
        print(f"[AUDIO INFERENCE] Sample not found at: {aud_sample}")

    # 5. Run Video Inference (Sample)
    vid_sample = Path(__file__).resolve().parent.parent / "demo_samples" / "video" / "real" / "real_video_01.mp4"
    if vid_sample.exists():
        t0 = time.perf_counter()
        vid_res = model_manager.video_service.predict(str(vid_sample))
        t_vid_ms = (time.perf_counter() - t0) * 1000.0
        model_manager.record_latency("video", t_vid_ms)
        print(f"[VIDEO INFERENCE] Latency: {t_vid_ms:.2f} ms | Fake Prob: {vid_res.get('fake_prob') * 100:.1f}% | File: {vid_sample.name}")
    else:
        print(f"[VIDEO INFERENCE] Sample not found at: {vid_sample}")

    # 6. Run Multimodal Fusion
    t0 = time.perf_counter()
    fused_score, breakdown, verdict = fusion_engine.fuse_scores({"image": 18.5, "audio": 12.0, "text": 22.0})
    t_fus_ms = (time.perf_counter() - t0) * 1000.0
    model_manager.record_latency("fusion", t_fus_ms)
    print(f"[FUSION INFERENCE] Latency: {t_fus_ms:.2f} ms | Fused Score: {fused_score:.1f}% | Verdict: {verdict}")

    # 7. Final updated detailed status
    updated_status = model_manager.get_detailed_status()
    print("\n====================================================================")
    print("FINAL MEASURED ENGINE LATENCY & STATUS SUMMARY")
    print("====================================================================")
    print(f"Overall System Status: {updated_status['status'].upper()}")
    print(f"Overall Health Score:  {updated_status['healthScore']}%")
    print("-" * 68)
    print(f"{'Engine':<10} | {'Ready':<7} | {'Model Name':<42} | {'Latency':>10}")
    print("-" * 68)
    for eng_name, eng_info in updated_status["engines"].items():
        lat_str = f"{eng_info['latencyMs']:.1f} ms" if eng_info['latencyMs'] is not None else "N/A"
        print(f"{eng_name.capitalize():<10} | {str(eng_info['ready']):<7} | {eng_info['modelName']:<42} | {lat_str:>10}")
    print("-" * 68)

if __name__ == "__main__":
    main()
