import sys
sys.path.insert(0, 'backend')
import json
from pathlib import Path
from app.ml.model_manager import model_manager

model_manager.initialize()

with open('demo_samples/metadata.json') as f:
    samples = json.load(f)

for s in samples:
    mod = s['modality']
    folder_mod = "images" if mod in ["image", "images"] else mod
    fn = s['filename']
    lbl = s['label']
    p = Path('demo_samples') / folder_mod / lbl / fn
    if not p.exists():
        print(f"Missing {p}")
        continue
    if mod == 'images':
        from PIL import Image
        img = Image.open(p)
        ai_prob = model_manager.image_service.predict(img)
        verdict = "AI-GENERATED" if ai_prob >= 0.5 else "REAL / AUTHENTIC"
        conf = ai_prob if ai_prob >= 0.5 else (1.0 - ai_prob)
        print(f"[IMAGE] {fn} (label={lbl}): AI prob={ai_prob*100:.1f}%, Conf={conf*100:.1f}%, Verdict={verdict}")
    elif mod == 'audio':
        fake_prob = model_manager.audio_service.predict(str(p))
        verdict = "AI-GENERATED" if fake_prob >= 0.5 else "REAL / AUTHENTIC"
        conf = fake_prob if fake_prob >= 0.5 else (1.0 - fake_prob)
        print(f"[AUDIO] {fn} (label={lbl}): AI prob={fake_prob*100:.1f}%, Conf={conf*100:.1f}%, Verdict={verdict}")
    elif mod == 'video':
        res = model_manager.video_service.predict(str(p))
        fake_prob = res['fake_prob']
        verdict = "AI-GENERATED" if fake_prob >= 0.5 else "REAL / AUTHENTIC"
        conf = fake_prob if fake_prob >= 0.5 else (1.0 - fake_prob)
        print(f"[VIDEO] {fn} (label={lbl}): AI prob={fake_prob*100:.1f}%, Conf={conf*100:.1f}%, Verdict={verdict}")
    elif mod == 'text':
        with open(p, 'r', encoding='utf-8') as tf:
            txt = tf.read()
        res = model_manager.text_service.predict(txt)
        fake_prob = res.get('fake_prob', 0)
        verdict = "AI-GENERATED" if fake_prob >= 0.5 else "REAL / AUTHENTIC"
        conf = fake_prob if fake_prob >= 0.5 else (1.0 - fake_prob)
        print(f"[TEXT] {fn} (label={lbl}): AI prob={fake_prob*100:.1f}%, Conf={conf*100:.1f}%, Verdict={verdict}")
