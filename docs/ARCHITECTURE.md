# System Architecture Document

## AUTHENTIQ AI — Multimodal Content Forensics & Authenticity Detection Platform

---

### Document Control Metadata
* **Document Identifier:** ARCH-AUTHQ-2026-V1
* **Version:** 1.0.0
* **Status:** Active / Repository Baseline Architecture
* **Implementation State:** Fully Implemented & Verified in Codebase
* **Target Audience:** Systems Architects, Machine Learning Engineers, Academic Reviewers, Security Auditors

---

## 1. Architecture Overview

**AUTHENTIQ AI** is a client-server multimodal content forensics platform. The platform is architected to evaluate synthetic media and deepfakes across four modalities (**Text, Image, Audio, and Video**). It produces modality-specific confidence assessments alongside computational forensic signal indicators, integrating multi-evidence streams via an adaptive **Dynamic Decision-Level Weighted Fusion Engine**.

### 1.1 High-Level Architectural Diagram

```mermaid
graph TD
    subgraph Client["Presentation Layer (React 18 + TypeScript + Vite)"]
        UI[Forensic Workspaces & Dashboard]
        AuthC[AuthContext / Firebase Google Popup]
        PDFG[Client-Side Cryptographic PDF Exporter]
        DemoSel[Demo Sample Selector Component]
    end

    subgraph Gateway["API Gateway Layer (FastAPI ASGI @ Port 8000)"]
        CorsM[CORS Middleware & Exception Handlers]
        AuthG[JWT Bearer Security Guard]
        Router[API Sub-Routers /api/v1]
    end

    subgraph Engines["Forensic & Machine Learning Engines"]
        ImgEng["Image Engine<br/>(PyTorch EfficientNetV2-S + ELA/Noise)"]
        AudEng["Audio Engine<br/>(PyTorch AudioMLP 26-Feat + HPSS)"]
        VidEng["Video Engine<br/>(16-Frame Uniform Sampler + Drift)"]
        TxtEng["Text Engine<br/>(Shannon Entropy + Stylometric Rules)"]
        FusEng["Dynamic Fusion Engine<br/>(Late Decision Ensemble: Sum=1.0)"]
    end

    subgraph Storage["Data Persistence & File Layer"]
        DB[(SQLite database.db<br/>SQLAlchemy ORM)]
        ModelStore["Models Directory<br/>(*.pt weights & scaler.pkl)"]
        DemoStore["Demo Samples Catalog<br/>(metadata.json + media)"]
        TempStore["Ephemeral Temp Storage<br/>(Zero Media Retention)"]
    end

    UI -->|HTTPS / REST API Requests| Router
    AuthC -->|Bearer JWT Token| AuthG
    Router --> AuthG
    AuthG --> Router
    Router --> ImgEng
    Router --> AudEng
    Router --> VidEng
    Router --> TxtEng
    ImgEng --> FusEng
    AudEng --> FusEng
    VidEng --> FusEng
    TxtEng --> FusEng

    FusEng -->|Persist Scan Record| DB
    PDFG -.->|Mirror DB Metrics| DB
    ImgEng -.->|Load Weights| ModelStore
    AudEng -.->|Load MLP & Scaler| ModelStore
    Router -.->|Stream Chunks & Calc SHA-256| TempStore
    Router -.->|Serve Catalog| DemoStore
```

---

## 2. Frontend Architecture

### 2.1 Technology Stack (CURRENT IMPLEMENTATION)
* **Framework:** React `18.3.1` with Functional Components and React Hooks.
* **Language:** TypeScript `5.6.3` with strict typing (`strict: true`).
* **Build Tooling:** Vite `6.0.1` (`@vitejs/plugin-react`).
* **Routing:** `react-router-dom` `6.28.0` (Client-side Single Page Application routing).
* **Styling:** Custom Vanilla CSS Design System (`frontend/src/index.css`) with responsive CSS variables, dark/light theme support, and glassmorphic elevation tokens.
* **Component Icons:** `lucide-react` `0.468.0`.
* **Client PDF Generation:** `jspdf` `4.2.1` and `html2canvas` `1.4.1`.
* **Authentication SDKs:** `firebase` `12.18.0` and `@react-oauth/google` `0.13.5`.

### 2.2 Component Hierarchy & State Flow
```text
App.tsx
├── AuthProvider (AuthContext.tsx)
│   ├── State: user, token, isAuthenticated, isLoading
│   └── Actions: login(), register(), loginWithGoogle(), logout()
└── BrowserRouter
    ├── Header.tsx (Global Nav, System Health Indicator, User Profile, Theme Toggle)
    ├── Sidebar.tsx (Workspace Navigation: Image, Audio, Video, Text, Multimodal, History, Reports, Settings)
    └── Routes
        ├── Dashboard.tsx (QuickActions, RecentAnalyses, SystemOverview)
        ├── ImageDetection.tsx (Dropzone, DemoSampleSelector, Metric Cards, Artifact Badges)
        ├── AudioDetection.tsx (Audio Waveform, DemoSampleSelector, Spectral Metrics, HPSS Ratios)
        ├── VideoDetection.tsx (Video Player, Frame Extraction Grid, Temporal Drift Bar)
        ├── TextDetection.tsx (Textarea, Entropy Gauge, Burstiness Metric, Marker List)
        ├── MultimodalAnalysis.tsx (Multi-file Ingestion, Dynamic Fusion Matrix, Normalized Weight Visualizer)
        ├── History.tsx (Searchable/Filterable Scan Table, Delete Actions)
        ├── Reports.tsx (Dossier View, SHA-256 Provenance Viewer, PDF Export Trigger)
        ├── Settings.tsx (Confidence Threshold Slider, Account Plan Overview)
        └── Login.tsx (Tabbed Email/Password + Google OAuth Popup Trigger)
```

---

## 3. Backend Architecture

### 3.1 Technology Stack (CURRENT IMPLEMENTATION)
* **Web Framework:** FastAPI `0.109.0+` (Python 3.10+ compatible).
* **ASGI Server:** Uvicorn `0.27.0+` (Asynchronous event loop).
* **Data Validation & Schemas:** Pydantic `2.6.0+` & Pydantic-Settings `2.1.0+`.
* **ORM & Database:** SQLAlchemy `2.0.25+` with SQLite (`database.db`).
* **Deep Learning Runtime:** PyTorch `2.0.0+` (`torch`, `torchvision`).
* **Audio DSP Engine:** Librosa `0.10.1+`, `scipy` `1.11.0+`, `joblib` `1.3.0+`.
* **Computer Vision:** OpenCV (`opencv-python-headless` `4.9.0+`), Pillow (`PIL` `10.2.0+`).
* **Security & Cryptography:** `passlib[bcrypt]`, `python-jose[cryptography]`, `google-auth`.

### 3.2 Lifespan & Initialization Pipeline
```mermaid
sequenceDiagram
    autonumber
    participant Fast as FastAPI Application
    participant DB as SQLite / SQLAlchemy
    participant Init as init_checkpoints.py
    participant MM as ModelManager
    participant Warm as Warmup Benchmarks

    Fast->>DB: Base.metadata.create_all(bind=engine)
    Note over DB: Ensures users, prediction_history, and forensic_reports tables exist
    Fast->>MM: model_manager.initialize()
    MM->>Init: init_checkpoints()
    Note over Init: Checks models/image/*.pt and models/audio/*.pt; auto-provisions if missing
    MM->>MM: Load ImageModelService (EfficientNetV2-S on CPU/CUDA)
    MM->>MM: Load AudioModelService (AudioMLP + scaler.pkl)
    MM->>MM: Load VideoModelService (OpenCV Frame Sampler)
    MM->>MM: Load TextModelService (Stylometric Forensics)
    MM->>Warm: _run_warmup_benchmarks()
    Note over Warm: Measures live CPU latency baseline (Text, Image, Audio, Video, Fusion)
    Fast-->>Fast: Startup complete -> Serving on Port 8000
```

---

## 4. Detection Engine & Pipeline Architecture

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                AUTHENTIQ AI DETECTOR SUITE                             │
├────────────────────────────────┬───────────────────────────────────────────────────────┤
│ ENGINE / MODALITY              │ ARCHITECTURE & METHODOLOGY                            │
├────────────────────────────────┼───────────────────────────────────────────────────────┤
│ Image Forensics (Deep Model)   │ PyTorch EfficientNetV2-S (Transfer Learning)          │
│ Image Forensics (Signal)       │ Error Level Analysis (Q=90), High-Pass Filter, Noise  │
├────────────────────────────────┼───────────────────────────────────────────────────────┤
│ Audio Forensics (Deep Model)   │ PyTorch AudioMLP (3-Layer Neural Net, 26 Features)    │
│ Audio Forensics (Signal)       │ Librosa Spectral Moments, HPSS Harmonic Energy Ratio  │
├────────────────────────────────┼───────────────────────────────────────────────────────┤
│ Video Forensics (Spatial-Temp) │ 16-Frame Uniform Sampler + Frame EfficientNetV2-S     │
│ Video Forensics (Signal)       │ Inter-Frame Standard Deviation Drift (sigma_drift)    │
├────────────────────────────────┼───────────────────────────────────────────────────────┤
│ Text Forensics (Stylometric)   │ Shannon Token Entropy, Burstiness, AI Discourse Marks │
├────────────────────────────────┼───────────────────────────────────────────────────────┤
│ Multimodal Fusion (Ensemble)   │ Dynamic Weight Normalization Late Fusion (Sum = 1.0)  │
└────────────────────────────────┴───────────────────────────────────────────────────────┘
```

### 4.1 Image Detection Pipeline (CURRENT IMPLEMENTATION)
1. **Payload Ingestion**: File streamed chunk-by-chunk to calculate `fileHash` (`sha256:...`) and saved to temporary file path.
2. **PIL Image Loading**: Verification of RGB format and resolution.
3. **Deep Neural Inference**:
   * Preprocessed with `Resize((224, 224))`, `ToTensor()`, and ImageNet normalization.
   * Forward pass through `EfficientNetV2-S` binary classifier head (`Linear(1280, 2)`).
   * Softmax calculation to extract fake probability: $P(\text{FAKE}) = \frac{e^{z_1}}{e^{z_0} + e^{z_1}}$.
4. **Computational Forensics**:
   * **Error Level Analysis (ELA)**: Controlled in-memory recompression at $Q=90$; delta calculated as $\Delta = |I_{\text{orig}} - I_{\text{recomp}}|$.
   * **High-Frequency Residual Analysis**: Gaussian blur subtraction ($\sigma=2$) yielding edge gradient density and high-frequency energy $E_{\text{hf}} = \frac{1}{N}\sum R^2$.
   * **Sensor Noise Residual Floor**: $3 \times 3$ spatial median filter residual calculating noise RMS energy.
5. **Database Logging**: Result persisted in `PredictionHistory` with user linkage.

```mermaid
flowchart TD
    A[Image Upload JPEG/PNG/WEBP] --> B[Stream Chunks & Compute SHA-256]
    B --> C[Save Temp File & Open PIL RGB]
    C --> D[Neural Branch: Resize 224x224 & Normalize]
    C --> E[Forensic Branch 1: In-Memory JPEG Q=90 Recompression]
    C --> F[Forensic Branch 2: Gaussian Blur sigma=2 Subtraction]
    C --> G[Forensic Branch 3: 3x3 Spatial Median Filter Residual]
    D --> H[EfficientNetV2-S Forward Pass]
    E --> I[Compute ELA Mean/Max Error Delta]
    F --> J[Compute High-Frequency Energy & Edge Density]
    G --> K[Compute Sensor Noise Floor RMS Energy]
    H --> L[Extract Raw Fake Probability %]
    I & J & K --> M[Construct ForensicArtifacts Array]
    L & M --> N[Resolve Verdict & Log to SQLite Database]
```

### 4.2 Audio Detection Pipeline (CURRENT IMPLEMENTATION)
1. **Audio Ingestion**: Audio file validated, SHA-256 hashed, and stored ephemerally.
2. **DSP Feature Extraction (`librosa`)**: Loaded at $22,050\text{ Hz}$ mono (duration $\le 30\text{s}$). Extracts 26 features:
   * `chroma_stft`, `rms`, `spectral_centroid`, `spectral_bandwidth`, `rolloff`, `zero_crossing_rate`, `mfcc1` through `mfcc20`.
3. **Feature Scaling**: Scaled using `StandardScaler` (`models/audio/preprocessor/scaler.pkl`).
4. **Neural MLP Inference**:
   * Forward pass through 3-layer `AudioMLP` (`Linear(26, 128)` $\to$ `BatchNorm1d` $\to$ `ReLU` $\to$ `Dropout` $\to$ `Linear(128, 64)` $\to$ `BatchNorm1d` $\to$ `ReLU` $\to$ `Dropout` $\to$ `Linear(64, 2)`).
5. **Harmonic Consistency & Spectral Flatness**:
   * Harmonic-Percussive Source Separation (HPSS) via median-filtered spectrograms to compute Harmonic Energy Ratio.
   * Spectral flatness calculation across frequency bins.

### 4.3 Video Detection Pipeline (CURRENT IMPLEMENTATION)
1. **Video Decoding (`OpenCV`)**: Video opened via `cv2.VideoCapture`.
2. **Uniform Temporal Sampling**: Total frame count $T$ divided into $N=16$ uniform intervals: $f_i = \lfloor i \times \frac{T}{16} \rfloor$.
3. **Frame-Level Neural Inference**: Each sampled frame is converted to PIL RGB and evaluated through the `ImageModelService` (`EfficientNetV2-S`), generating 16 frame scores $s_1, \dots, s_{16}$.
4. **Temporal Drift Analysis**:
   $$\bar{s} = \frac{1}{16}\sum_{i=1}^{16} s_i \quad , \quad \sigma_{\text{drift}} = \sqrt{\frac{1}{16}\sum_{i=1}^{16}(s_i - \bar{s})^2}$$
   $$\text{Final Video Score} = (0.70 \times \bar{s} + 0.30 \times \max(s_i)) \times 100.0$$

### 4.4 Text Detection Pipeline (CURRENT IMPLEMENTATION)
1. **Text Parsing**: UTF-8 string tokenized into words and sentence spans.
2. **Shannon Token Entropy**:
   $$H(X) = -\sum_{i=1}^{K} P(w_i) \log_2 P(w_i)$$
3. **Sentence Length Burstiness**: Ratio of sentence length standard deviation to sentence length mean ($\frac{\sigma}{\mu + 1e-6}$).
4. **Formulaic AI Discourse Markers**: Substring frequency scan across curated AI markers (*"in conclusion"*, *"testament to"*, *"delve into"*, *"foster"*).

---

## 5. Multimodal Fusion Architecture

### 5.1 Dynamic Decision-Level Late Fusion (CURRENT IMPLEMENTATION)
The fusion engine aggregates modality scores dynamically without requiring fixed quad-modal inputs.

```mermaid
graph TD
    subgraph Inputs["Active Submitted Modalities"]
        T["Text Score (0-100)<br/>Base Weight: 0.20"]
        I["Image Score (0-100)<br/>Base Weight: 0.25"]
        A["Audio Score (0-100)<br/>Base Weight: 0.20"]
        V["Video Score (0-100)<br/>Base Weight: 0.35"]
    end

    subgraph Normalization["Dynamic Weight Normalizer"]
        Sum["Compute Active Weight Sum<br/>W_active = sum(w_k for k in Active)"]
        Norm["Compute Normalized Weights<br/>w_i_norm = w_i / W_active"]
        Check["Mathematical Invariant<br/>sum(w_i_norm) == 1.000"]
    end

    subgraph Ensemble["Decision Calculation"]
        Score["Compute Fused Score<br/>S_fused = sum(w_i_norm * S_i)"]
        Thresh["Compare against User Threshold theta"]
        Verdict["Resolve Final Verdict<br/>(Likely Manipulated / Authentic / Uncertain)"]
    end

    T & I & A & V --> Sum
    Sum --> Norm --> Check --> Score --> Thresh --> Verdict
```

### 5.2 Fusion Normalization Proof
For any active modality subset $\mathcal{A} \subseteq \{\text{text}, \text{image}, \text{audio}, \text{video}\}$:
$$S_{\text{fused}} = \sum_{i \in \mathcal{A}} \left( \frac{w_i}{\sum_{k \in \mathcal{A}} w_k} \right) S_i$$

---

## 6. Authentication & Data Security Architecture

### 6.1 Authentication Flow (CURRENT IMPLEMENTATION)

```mermaid
sequenceDiagram
    autonumber
    participant User as User / Browser
    participant Client as React Client (Firebase SDK)
    participant Google as Google Identity Server
    participant Backend as FastAPI Auth Router
    participant DB as SQLite DB

    alt Firebase Google OAuth Flow
        User->>Client: Click "Continue with Google"
        Client->>Google: signInWithGooglePopup()
        Google-->>Client: Firebase UserCredential (ID Token)
        Client->>Backend: POST /api/v1/auth/google {id_token}
        Backend->>Google: Verify token with official Google x509 certs
        Google-->>Backend: Verified Token Claims (email, sub, name)
        Backend->>DB: Query User by google_sub or email (link if exists)
        DB-->>Backend: User Record (usr-xxxx)
        Backend-->>Client: Return AUTHENTIQ Bearer JWT (HS256)
    else Standard Email / Password Flow
        User->>Client: Submit email & password
        Client->>Backend: POST /api/v1/auth/login {email, password}
        Backend->>DB: Query User by email
        Backend->>Backend: Verify bcrypt hash
        Backend-->>Client: Return AUTHENTIQ Bearer JWT (HS256)
    end
    Note over Client: Stores JWT in localStorage ('authq_token')
    Client->>Backend: Authenticated API Call (Headers: Bearer JWT)
    Backend-->>Client: 200 OK Authorized Response
```

---

## 7. Database Architecture

### 7.1 Entity Relationship Diagram (CURRENT IMPLEMENTATION)

```mermaid
erDiagram
    users ||--o{ prediction_history : "executes"
    users ||--o{ forensic_reports : "generates"
    prediction_history ||--o| forensic_reports : "originates"

    users {
        string id PK "usr-xxxx (UUID hex)"
        string email UK "Indexed unique email"
        string password_hash "Bcrypt hashed string"
        string google_sub UK "Unique Google subject ID"
        string name "Analyst display name"
        string role "Analyst / Administrator"
        string plan "Pro Forensic Plan"
        float confidence_threshold "Default 75.0%"
        boolean zero_retention "Default True"
        datetime created_at "UTC timestamp"
        datetime last_login "UTC timestamp"
    }

    prediction_history {
        string id PK "scan-xxxx (UUID hex)"
        string analysis_id UK "Unique analysis identifier"
        string user_id FK "References users.id"
        string type "text / image / audio / video / multimodal"
        string filename "Original file name"
        string verdict "Authentic / Likely Manipulated / Uncertain"
        float confidence_score "Overall score 1.0 - 99.0%"
        float text_score "Modality breakdown score"
        float image_score "Modality breakdown score"
        float audio_score "Modality breakdown score"
        float video_score "Modality breakdown score"
        text summary "Natural language forensic summary"
        text artifacts_json "JSON array of ForensicArtifact objects"
        text indicators_json "JSON array of indicator strings"
        float processing_time "Execution latency in seconds"
        string engine_mode "real / demo / fallback"
        string file_hash "sha256:<64-hex-digits>"
        datetime created_at "UTC timestamp"
    }

    forensic_reports {
        string id PK "rep-xxxx (UUID hex)"
        string report_number UK "AUTH-2026-XXXX-X format"
        string user_id FK "References users.id"
        string analysis_id FK "References prediction_history.analysis_id"
        string title "Report dossier title"
        string target_file "Target media file name"
        string type "Modality type"
        string verdict "Exact match from prediction_history"
        float confidence_score "Exact match from prediction_history"
        string generated_date "Formatted date string"
        string file_hash "Exact match sha256 checksum"
        string status "Ready / Archived / Draft"
        string analyst "Analyst name badge"
        datetime created_at "UTC timestamp"
    }
```

---

## 8. File & Data Flow Architecture

### 8.1 End-to-End Cryptographic Evidence Pipeline (CURRENT IMPLEMENTATION)
The platform enforces a strict cryptographic chain-of-custody model:

```text
[User Binary Upload]
        │
        ▼
[Chunked Streaming (64KB chunks)] ──> [hashlib.sha256().update(chunk)] ──> [sha256:a26acb...]
        │
        ▼
[Ephemeral File on Disk (/uploads/temp_xxxx)]
        │
        ▼
[Modality Feature Extraction & Neural Forward Pass]
        │
        ▼
[finally: cleanup_temp_file() -> Immediate Unlink]
        │
        ▼
[PredictionHistory Database Record] (Stores sha256:a26acb...)
        │
        ▼
[POST /api/v1/reports] (Inherits sha256:a26acb... directly from DB)
        │
        ▼
[Client PDF Dossier Export] (Renders identical sha256:a26acb...)
```

---

## 9. Model Lifecycle & Artifact Management

```mermaid
graph TD
    subgraph Offline["Offline Model Training & Preparation (CURRENT)"]
        D1["Real & Fake Face Dataset"] -->|Transfer Learning| T1["train_image.py<br/>(EfficientNetV2-S Head Tuning)"]
        T1 -->|Export Weights| C1["models/image/image_efficientnetv2s_best.pt"]
        
        D2["LibriSpeech + Neural TTS"] -->|Feature Extraction| T2["Librosa 22050Hz Extraction"]
        T2 -->|Fit Scaler| C2["models/audio/preprocessor/scaler.pkl"]
        T2 -->|Train MLP| C3["models/audio/audio_mlp_best.pt"]
    end

    subgraph Runtime["Runtime Server Startup & Auto-Provisioning (CURRENT)"]
        Boot["FastAPI Server Boot"] --> Init["init_checkpoints.py"]
        Init -->|Verify / Auto-Provision| C1 & C2 & C3
        Init --> MM["ModelManager.initialize()"]
        MM --> ImageSvc["ImageModelService"]
        MM --> AudioSvc["AudioModelService"]
        MM --> VideoSvc["VideoModelService"]
        MM --> TextSvc["TextModelService"]
    end

    subgraph Inference["Live Inference Pipeline (CURRENT)"]
        Request["User Detection Request"] --> MM
        ImageSvc & AudioSvc & VideoSvc & TextSvc --> Fusion["fusion_engine.fuse_scores()"]
        Fusion --> Response["AnalysisResponsePayload"]
    end
```

---

## 10. Configuration & Environment Management

```text
Configuration Hierarchy (app/config.py)
├── System Environment Variables (Highest Precedence)
├── .env File (Local Overrides: backend/.env or root .env)
│   ├── APP_NAME, APP_VERSION, DEBUG
│   ├── API_PREFIX (/api/v1)
│   ├── FRONTEND_URL (http://localhost:5173)
│   ├── DATABASE_URL (sqlite:///database.db)
│   ├── MAX_FILE_SIZE_MB (100)
│   ├── DEMO_MODE (false)
│   ├── JWT_SECRET (Loaded dynamically from environment)
│   └── Base Modality Weights (TEXT=0.20, IMAGE=0.25, AUDIO=0.20, VIDEO=0.35)
└── Resolved Model Paths (Auto-resolves across project hierarchy)
    ├── RESOLVED_IMAGE_MODEL_PATH -> models/image/image_efficientnetv2s_best.pt
    ├── RESOLVED_AUDIO_MODEL_PATH -> models/audio/audio_mlp_best.pt
    └── RESOLVED_AUDIO_SCALER_PATH -> models/audio/preprocessor/scaler.pkl
```

---

## 11. Testing & Quality Assurance Architecture

### 11.1 Test Topology (CURRENT IMPLEMENTATION)
The system includes 45 automated test cases structured across distinct functional domains in `backend/tests/`:

1. **`test_api.py` (11 Tests)**: Endpoint parameter validation, HTTP status codes, empty input rejection, unauthorized access blocking.
2. **`test_auth.py` (9 Tests)**: User registration, password verification, invalid login handling, Google OAuth verification, Firebase ID token exchange, protected route authorization.
3. **`test_multimodal_and_models.py` (13 Tests)**: Direct neural model inference, Librosa acoustic extraction, ELA spatial analysis, HPSS harmonic consistency, corrupted file handling, demo sample validation.
4. **`test_phase5_health.py` (4 Tests)**: Dynamic health schema, system status metrics, graceful degradation on engine failure, rolling latency benchmark recording.
5. **`test_phase6_hardening.py` (8 Tests)**: End-to-end user lifecycles, multimodal combination permutations (A: Text+Image, B: Text+Audio, C: Image+Audio, D: Quad-modal), user data isolation.

### 11.2 Test Execution Flow
```text
python -m pytest backend/tests -v
├── Collected: 45 Items
├── Execution Time: ~37-60 seconds (including full PyTorch and Librosa signal passes)
└── Status: 100% Passed (45/45)
```

---

## 12. Deployment Architecture & Scalability

### 12.1 Current Local Deployment (CURRENT IMPLEMENTATION)
* **Backend Runtime:** Uvicorn ASGI running on `http://localhost:8000`.
* **Frontend Runtime:** Vite Development / Preview Server on `http://localhost:5173` (Production build served via static web server).
* **Database:** Embedded SQLite database file located at `backend/database.db`.
* **Model Storage:** Local filesystem storage under `models/`.

```text
┌─────────────────────────────────┐       ┌─────────────────────────────────┐
│        Frontend Server          │       │         Backend Server          │
│   Vite / Nginx @ Port 5173      │──────>│     Uvicorn ASGI @ Port 8000    │
│   Static HTML / JS / Assets     │ REST  │     FastAPI Application         │
└─────────────────────────────────┘       └────────────────┬────────────────┘
                                                           │
                                                           ▼
                                          ┌─────────────────────────────────┐
                                          │      Local File & DB Layer      │
                                          │   • SQLite (database.db)        │
                                          │   • Models (models/*.pt)        │
                                          │   • Demos (demo_samples/*)      │
                                          └─────────────────────────────────┘
```

### 12.2 Production Scalability Architecture (PLANNED)
* **Containerization:** Docker containerization with multi-stage builds for frontend (Nginx) and backend (Python 3.11-slim + PyTorch CPU/CUDA).
* **Database Migration:** Seamless transition from SQLite to PostgreSQL via SQLAlchemy connection string configuration (`DATABASE_URL=postgresql://...`).
* **Asynchronous Inference Queue:** Celery / Redis task queue for heavy video processing workflows exceeding standard HTTP request timeouts.

---

## 13. Known Architectural Limitations & Roadmap

### 13.1 Current Implementation vs. Roadmap Matrix

| Component | Current Implementation | Roadmap (v2.0 / v2.1) | Architectural Status |
|---|---|---|:---:|
| **Image Backbone** | EfficientNetV2-S (Binary Transfer Learning) | Multi-Backbone Ensemble (EfficientNet + CLIP) | **CURRENT IMPLEMENTATION** |
| **Audio Model** | 3-Layer MLP on 26 Librosa Features | Wav2Vec 2.0 / HuBERT Acoustic Embeddings | **CURRENT IMPLEMENTATION** |
| **Video Engine** | 16-Frame Uniform Sampler + Drift ($\sigma_{\text{drift}}$) | 3D Video Vision Transformer (ViViT) + rPPG Pulse | **CURRENT IMPLEMENTATION** |
| **Video Upgrade** | Xception / FaceForensics++ Pipeline | Production Deployment with Temporal Sequence Models | **PLANNED** |
| **Text Forensics** | Shannon Token Entropy & Stylometric Heuristics | Fine-Tuned DeBERTa-v3 Forensic LLM | **CURRENT IMPLEMENTATION** |
| **Fusion Layer** | Decision-Level Dynamic Weight Normalization ($\sum w = 1$) | Latent Feature Cross-Attention Multimodal Transformer | **CURRENT IMPLEMENTATION** |
| **Database** | Embedded SQLite with SQLAlchemy ORM | Distributed PostgreSQL + Object Storage (S3) | **CURRENT IMPLEMENTATION** |
| **Hardware** | Single-Node CPU / CUDA Auto-Detection | Distributed GPU Inference Cluster with Celery | **CURRENT IMPLEMENTATION** |
