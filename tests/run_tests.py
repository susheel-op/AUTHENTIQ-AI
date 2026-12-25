"""
AUTHENTIQ AI - Test Runner Script
Executes full PyTest automated test suite across backend API, authentication, ML models, and forensic pipelines.
"""
import sys
import subprocess
from pathlib import Path

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    backend_tests = project_root / "backend" / "tests"
    cmd = [sys.executable, "-m", "pytest", str(backend_tests), "-v"]
    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=str(project_root))
    sys.exit(result.returncode)
