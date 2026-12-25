import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent
cand = root_dir / "backend"
if (cand / "app").exists() and str(cand) not in sys.path:
    sys.path.insert(0, str(cand))
