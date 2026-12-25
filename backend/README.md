# AUTHENTIQ AI — FastAPI Backend

Complete, production-ready Python backend for **AUTHENTIQ AI**, featuring real ML model inference (PyTorch EfficientNetV2-S, Audio MLP, OpenCV video sampling), decision-level dynamic fusion engine, and SQLite database persistent history/reports.

## Architecture

```text
React / Vite Frontend
        ↓
src/services/api.ts
        ↓
FastAPI Backend (http://localhost:8000/api/v1)
        ↓
├── API Routers (/detect/text, /image, /audio, /video, /multimodal, /history, /reports)
├── ModelManager (PyTorch / Librosa / OpenCV)
├── Dynamic Fusion Engine
└── SQLite Database (PredictionHistory & ForensicReport tables)
```

## Running the Backend

1. **Activate virtual environment or install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Start the FastAPI server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Interactive API Documentation**:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

4. **Run Automated Tests**:
   ```bash
   pytest tests/
   ```
