# Software Requirements Specification (SRS)

## AUTHENTIQ AI — Multimodal Content Forensics & Authenticity Detection Platform

---

### Document Information
* **Document Identifier:** SRS-AUTHQ-2026-V1
* **Version:** 1.0.0
* **Status:** Approved / Repository Baseline Specification
* **System Architecture:** Distributed Client-Server (React SPA + FastAPI ASGI Backend)
* **Target Environment:** Python 3.10+ / Node.js 18+ / PyTorch / SQLite

---

## 1. Introduction

### 1.1 Document Overview
This Software Requirements Specification (SRS) provides a formal, comprehensive technical specification for **AUTHENTIQ AI**, an academic multimodal AI platform engineered to detect synthetic, manipulated, and AI-generated digital media across four primary modalities: **Text, Image, Audio, and Video**. 

This document defines the functional requirements, non-functional requirements, algorithmic specifications, mathematical formulations, database schemas, API contracts, security architectures, explainability guarantees, error-handling mechanisms, and verification criteria implemented within the active repository.

---

## 2. Purpose
The purpose of AUTHENTIQ AI is to deliver an empirical, explainable, and multi-layered forensic screening system that addresses the proliferation of generative deepfakes, synthetic speech vocoders, and AI-authored text. 

The software fulfills three primary operational goals:
1. **Modality-Specific Analysis**: Dedicated neural and heuristic pipelines designed to screen individual media files.
2. **Dynamic Decision Fusion**: An adaptive decision-level ensemble engine that dynamically resolves active modality weights ($\sum w = 1.0$) without penalizing missing media.
3. **Tamper-Evident Provenance**: End-to-end cryptographic SHA-256 evidence logging ensuring exact metric parity across database records, report views, and exported PDFs.

---

## 3. Scope

### 3.1 In-Scope Capabilities
* Dedicated detection workspaces for Text, Image, Audio, Video, and Multimodal combinations.
* Fine-tuned PyTorch convolutional inference (`EfficientNetV2-S`) for facial image manipulation.
* 26-feature PyTorch Multi-Layer Perceptron (`AudioMLP`) with Librosa acoustic extraction for synthetic voice detection.
* 16-frame uniform temporal sampling and prediction-drift standard deviation analysis for video inspection.
* Transparent linguistic entropy and stylometric burstiness analysis for AI-generated text.
* Algorithmic decision-level late fusion with dynamic weight normalization.
* Computational forensic signal extraction (Error Level Analysis, High-Frequency Spatial Energy, 2D Noise Floor RMS, Acoustic Spectral Moments, HPSS Harmonic Ratio).
* Ephemeral upload handling with cryptographic chunked binary SHA-256 checksumming.
* User authentication (Bcrypt email/password + Firebase Google OAuth with RS256 token validation).
* User-isolated scan history, threshold settings, and cryptographic PDF forensic report generation.
* Automated health, latency benchmark, and engine discovery API endpoints.

### 3.2 Out-of-Scope Capabilities
* Real-time live streaming video / RTMP stream interception (batch file upload only).
* Hardware-level Photo-Response Non-Uniformity (PRNU) camera sensor serial attribution.
* Fine-tuned large language models (LLMs) requiring multi-GPU server infrastructure.
* End-to-end deep feature cross-attention fusion (planned for v2.0).
* Universal deepfake detection guarantees against unknown zero-day generative architectures.

---

## 4. Definitions and Terminology

| Term / Acronym | Definition |
|---|---|
| **ASGI** | Asynchronous Server Gateway Interface (FastAPI / Uvicorn runtime). |
| **AudioMLP** | 3-layer Multi-Layer Perceptron neural network trained on 26 Librosa acoustic features. |
| **Burstiness** | The statistical variation in sentence lengths within a textual corpus ($\sigma / \mu$). |
| **ELA** | Error Level Analysis — analysis of JPEG recompression quantization error deltas at $Q=90$. |
| **HPSS** | Harmonic-Percussive Source Separation — separation of harmonic vocal components from percussive energy via median-filtered STFTs. |
| **JWT** | JSON Web Token — digitally signed token (`HS256`) used for stateless user session authorization. |
| **Late Fusion** | Decision-level aggregation combining high-level prediction probabilities from distinct modality classifiers. |
| **MFCC** | Mel-Frequency Cepstral Coefficients — representation of the short-term power spectrum of sound. |
| **PRNU** | Photo-Response Non-Uniformity — unique physical sensor pattern noise. |
| **RS256** | RSA Signature with SHA-256 asymmetric cryptographic algorithm used by Google Identity Services. |
| **Shannon Entropy** | Metric of statistical information density and unpredictability in token distributions. |
| **Temporal Drift** | The inter-frame standard deviation of frame-level classification scores across video sequences. |
| **ZCR** | Zero-Crossing Rate — rate of sign-changes along a discrete audio signal. |

---

## 5. System Overview & Context

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                          AUTHENTIQ AI PLATFORM                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  PRESENTATION LAYER (React 18 + TypeScript + Vite + Tailwind CSS)           │
│  • Dashboard  • Image Forensics  • Audio Forensics  • Video Forensics        │
│  • Text Stylometry  • Multimodal Workspace  • History  • Reports  • Settings│
├─────────────────────────────────────────────────────────────────────────────┤
│  API GATEWAY / MIDDLEWARE LAYER (FastAPI ASGI @ Port 8000)                  │
│  • CORS Middleware  • JWT Bearer Auth Guard  • Global Validation Exception  │
├─────────────────────────────────────────────────────────────────────────────┤
│  DETECTION & FORENSIC PIPELINE LAYER                                        │
│  ┌──────────────────────┬──────────────────────┬─────────────────────────┐  │
│  │ Image Pipeline       │ Audio Pipeline       │ Video Pipeline          │  │
│  │ • EfficientNetV2-S   │ • AudioMLP (26 feat) │ • 16-Frame Uniform      │  │
│  │ • ELA (Q=90)         │ • Librosa STFT / ZCR │ • Frame EfficientNetV2-S│  │
│  │ • Noise Residual RMS │ • HPSS Harmonic Ratio│ • Temporal Drift        │  │
│  ├──────────────────────┼──────────────────────┴─────────────────────────┤  │
│  │ Text Pipeline        │ Multimodal Fusion Engine                       │  │
│  │ • Shannon Entropy    │ • Dynamic Weight Normalization (Sum = 1.0)     │  │
│  │ • Stylometric Cadence│ • Dynamic Verdict Resolution Engine            │  │
│  └──────────────────────┴────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────────────────┤
│  DATA PERSISTENCE LAYER (SQLAlchemy + SQLite database.db)                   │
│  • Users  • PredictionHistory (scan-xxxx)  • ForensicReports (rep-xxxx)     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 6. User Roles and Permissions

| Role Identifier | Description | Permissions |
|---|---|---|
| **Anonymous (Public)** | Unauthenticated visitor accessing the platform. | May view landing page, read `/health` status, query demo sample catalog, view system overview. |
| **Analyst (Authenticated)** | Standard authenticated user (Email/Password or Google OAuth). | Full access to single and multimodal detection workspaces, file uploading, personal scan history, personal report generation, PDF export, custom threshold configuration. |
| **System Administrator** | Operational maintainer. | Access to detailed backend logs, model weights initialization scripts, and system health status benchmarks. |

---

## 7. Functional Requirements

### 7.1 Image Detection Pipeline (FR-IMG)
* **`FR-IMG-001`** `[Implemented]`: The system SHALL accept image file uploads in `JPEG`, `PNG`, `WEBP`, and `BMP` formats up to 100 MB.
* **`FR-IMG-002`** `[Implemented]`: The system SHALL preprocess input images by resizing to $224 \times 224$ pixels and applying ImageNet normalization ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$).
* **`FR-IMG-003`** `[Implemented]`: The system SHALL execute inference using the fine-tuned PyTorch `EfficientNetV2-S` binary classification model loaded from `models/image/image_efficientnetv2s_best.pt`.
* **`FR-IMG-004`** `[Implemented]`: The system SHALL execute Error Level Analysis (ELA) by re-compressing the image in memory at JPEG quality factor $Q=90$, computing the absolute pixel difference $\Delta = |I_{\text{orig}} - I_{\text{recomp}}|$, and calculating mean error, standard deviation, and maximum error.
* **`FR-IMG-005`** `[Implemented]`: The system SHALL compute High-Frequency Spatial Residuals by applying a Gaussian blur ($\sigma=2$) to the grayscale image, computing $R_{\text{hf}} = |I_{\text{gray}} - I_{\text{blur}}|$, and measuring high-frequency energy $E_{\text{hf}} = \frac{1}{N}\sum R^2$ and edge gradient density percentage.
* **`FR-IMG-006`** `[Implemented]`: The system SHALL extract 2D Spatial Noise Residuals by filtering with a $3 \times 3$ median filter and calculating the noise floor standard deviation and RMS energy.
* **`FR-IMG-007`** `[Implemented]`: The system SHALL return an `AnalysisResponsePayload` containing `analysisId`, `verdict`, `confidenceScore` (1.0% to 99.0%), `fileHash` (`sha256:...`), and an array of `ForensicArtifact` objects.

### 7.2 Audio Detection Pipeline (FR-AUD)
* **`FR-AUD-001`** `[Implemented]`: The system SHALL accept audio uploads in `WAV`, `MP3`, `AAC`, `FLAC`, `OGG`, and `M4A` formats up to 100 MB.
* **`FR-AUD-002`** `[Implemented]`: The system SHALL load and resample audio waveforms to $22,050\text{ Hz}$ mono with a maximum duration of $30.0$ seconds via `librosa`.
* **`FR-AUD-003`** `[Implemented]`: The system SHALL extract a 26-dimensional acoustic feature vector comprising:
  * Mean Chroma STFT (`chroma_stft`)
  * Root Mean Square Energy (`rms`)
  * Spectral Centroid (`spectral_centroid`)
  * Spectral Bandwidth (`spectral_bandwidth`)
  * Spectral Rolloff at 85% energy boundary (`rolloff`)
  * Zero-Crossing Rate (`zero_crossing_rate`)
  * 20 Mel-Frequency Cepstral Coefficients (`mfcc1` through `mfcc20`)
* **`FR-AUD-004`** `[Implemented]`: The system SHALL normalize the 26 acoustic features using the serialized Scikit-learn `StandardScaler` loaded from `models/audio/preprocessor/scaler.pkl`.
* **`FR-AUD-005`** `[Implemented]`: The system SHALL execute neural classification using the 3-layer `AudioMLP` architecture (`Linear(26, 128)` $\to$ `BatchNorm1d` $\to$ `ReLU` $\to$ `Dropout(0.3)` $\to$ `Linear(128, 64)` $\to$ `BatchNorm1d` $\to$ `ReLU` $\to$ `Dropout(0.3)` $\to$ `Linear(64, 2)`).
* **`FR-AUD-006`** `[Implemented]`: The system SHALL compute Harmonic-Percussive Source Separation (HPSS) to determine the Harmonic Energy Ratio ($\frac{\sum y_{\text{harm}}^2}{\sum y_{\text{harm}}^2 + \sum y_{\text{perc}}^2} \times 100\%$) and acoustic Spectral Flatness.

### 7.3 Video Detection Pipeline (FR-VID)
* **`FR-VID-001`** `[Implemented]`: The system SHALL accept video uploads in `MP4`, `MOV`, `AVI`, and `WEBM` formats up to 100 MB.
* **`FR-VID-002`** `[Implemented]`: The system SHALL uniformly sample $N=16$ equidistant frames across the video timeline using OpenCV `VideoCapture`.
* **`FR-VID-003`** `[Implemented]`: The system SHALL pass each sampled frame through the `ImageModelService` (`EfficientNetV2-S`) to produce a per-frame fake probability $s_i \in [0, 1]$.
* **`FR-VID-004`** `[Implemented]`: The system SHALL compute the temporal prediction-drift standard deviation $\sigma_{\text{drift}} = \sqrt{\frac{1}{N}\sum (s_i - \bar{s})^2}$.
* **`FR-VID-005`** `[Implemented]`: The system SHALL compute the aggregated video fake score as $S_{\text{video}} = (0.70 \times \bar{s} + 0.30 \times \max(s_i)) \times 100.0$.
* **`FR-VID-006`** `[Implemented]`: The system SHALL construct forensic artifacts representing sampled frame consistency and temporal prediction drift.

### 7.4 Text Detection Pipeline (FR-TXT)
* **`FR-TXT-001`** `[Implemented]`: The system SHALL accept raw UTF-8 textual strings between 10 and 50,000 characters.
* **`FR-TXT-002`** `[Implemented]`: The system SHALL compute Shannon Token Entropy over the token probability distribution:
  $$H = -\sum_{i=1}^{K} P(w_i) \log_2 P(w_i)$$
* **`FR-TXT-003`** `[Implemented]`: The system SHALL compute Sentence Length Burstiness as the ratio of standard deviation of sentence token lengths to the mean sentence length ($\frac{\sigma_{\text{lengths}}}{\mu_{\text{lengths}} + 1e-6}$).
* **`FR-TXT-004`** `[Implemented]`: The system SHALL evaluate the Type-Token Ratio (TTR) measuring vocabulary richness.
* **`FR-TXT-005`** `[Implemented]`: The system SHALL scan for formulaic AI discourse markers (*"in conclusion"*, *"it is crucial to"*, *"testament to"*, *"delve into"*, *"foster a"*, *"moreover"*, *"furthermore"*).
* **`FR-TXT-006`** `[Implemented]`: The system SHALL aggregate the stylometric indicators into an overall fake probability score without claiming fine-tuned LLM execution.

### 7.5 Multimodal Fusion Engine (FR-FUS)
* **`FR-FUS-001`** `[Implemented]`: The system SHALL accept any non-empty subset $\mathcal{A} \subseteq \{\text{text}, \text{image}, \text{audio}, \text{video}\}$.
* **`FR-FUS-002`** `[Implemented]`: The system SHALL apply base empirical weights: $w_{\text{text}}=0.20, w_{\text{image}}=0.25, w_{\text{audio}}=0.20, w_{\text{video}}=0.35$.
* **`FR-FUS-003`** `[Implemented]`: The system SHALL dynamically normalize active weights such that:
  $$w_i^{\text{norm}} = \frac{w_i}{\sum_{k \in \mathcal{A}} w_k} \quad \text{and} \quad \sum_{i \in \mathcal{A}} w_i^{\text{norm}} = 1.000$$
* **`FR-FUS-004`** `[Implemented]`: The system SHALL calculate the fused score $S_{\text{fused}} = \sum_{i \in \mathcal{A}} w_i^{\text{norm}} \times S_i$.
* **`FR-FUS-005`** `[Implemented]`: The system SHALL resolve the categorical verdict according to the user's active confidence threshold $\theta_{\text{confidence}}$:
  * **`Likely Manipulated`** if $S_{\text{fused}} \ge \theta_{\text{confidence}}$
  * **`Authentic`** if $S_{\text{fused}} \le (100.0 - \theta_{\text{confidence}})$
  * **`Uncertain`** if $(100.0 - \theta_{\text{confidence}}) < S_{\text{fused}} < \theta_{\text{confidence}}$

---

## 8. Authentication & Authorization Requirements

* **`FR-AUTH-001`** `[Implemented]`: The system SHALL support user registration via `POST /api/v1/auth/register` with email, password ($\ge 6$ chars), and full name.
* **`FR-AUTH-002`** `[Implemented]`: The system SHALL hash passwords using `bcrypt` with automatic salt generation before persisting to the database.
* **`FR-AUTH-003`** `[Implemented]`: The system SHALL authenticate credentials via `POST /api/v1/auth/login` and return a signed JWT bearer token (`HS256`, 1440-minute default expiration).
* **`FR-AUTH-004`** `[Implemented]`: The system SHALL support Google OAuth 2.0 authentication via Firebase popup exchange (`POST /api/v1/auth/google`).
* **`FR-AUTH-005`** `[Implemented]`: The backend SHALL cryptographically verify Firebase Google ID tokens using Google's official public x509 certificates and Identity Toolkit REST endpoint.
* **`FR-AUTH-006`** `[Implemented]`: The system SHALL link Google authentication profiles to existing user records by email to prevent duplicate accounts.
* **`FR-AUTH-007`** `[Implemented]`: The system SHALL validate JWT bearer tokens on all protected routes (`/detect/*`, `/history/*`, `/reports/*`, `/settings`) and return `HTTP 401 Unauthorized` if invalid or expired.

---

## 9. Data Persistence & Cryptographic Provenance Requirements

### 9.1 Database Schema (FR-DB)
* **`FR-DB-001`** `[Implemented]`: The system SHALL persist data in an SQLite database (`database.db`) using SQLAlchemy ORM.
* **`FR-DB-002`** `[Implemented]`: The system SHALL enforce the `users` table schema:
  `id` (String PK), `email` (String Unique), `password_hash` (String), `google_sub` (String Unique), `name` (String), `role` (String), `plan` (String), `confidence_threshold` (Float), `zero_retention` (Boolean), `created_at` (DateTime), `last_login` (DateTime).
* **`FR-DB-003`** `[Implemented]`: The system SHALL enforce the `prediction_history` table schema:
  `id` (String PK), `analysis_id` (String Unique), `user_id` (String FK), `type` (String), `filename` (String), `verdict` (String), `confidence_score` (Float), `text_score` (Float), `image_score` (Float), `audio_score` (Float), `video_score` (Float), `summary` (Text), `artifacts_json` (Text), `indicators_json` (Text), `processing_time` (Float), `engine_mode` (String), `file_hash` (String), `created_at` (DateTime).
* **`FR-DB-004`** `[Implemented]`: The system SHALL enforce the `forensic_reports` table schema:
  `id` (String PK), `report_number` (String Unique), `user_id` (String FK), `analysis_id` (String FK), `title` (String), `target_file` (String), `type` (String), `verdict` (String), `confidence_score` (Float), `generated_date` (String), `file_hash` (String), `status` (String), `analyst` (String), `created_at` (DateTime).

### 9.2 Cryptographic Evidence Integrity (FR-PROV)
* **`FR-PROV-001`** `[Implemented]`: The system SHALL stream uploaded binary chunks directly into `hashlib.sha256()` at upload time, producing a formatted string `sha256:<64-hex-digits>`.
* **`FR-PROV-002`** `[Implemented]`: The system SHALL guarantee that report generation via `POST /api/v1/reports` inherits the exact `file_hash`, `verdict`, and `confidence_score` from the source `prediction_history` record.
* **`FR-PROV-003`** `[Implemented]`: The system SHALL guarantee exact metric parity between the backend database record and the client-rendered PDF dossier.

---

## 10. System Health, Diagnostics & Demonstration Catalog

* **`FR-SYS-001`** `[Implemented]`: The system SHALL expose `GET /api/v1/health` returning overall operational status (`healthy`, `degraded`, `unhealthy`), health score percentage ($0.0\%$ to $100.0\%$), device (`cpu` or `cuda`), and readiness status for all 5 engines.
* **`FR-SYS-002`** `[Implemented]`: The system SHALL record rolling average execution latencies in milliseconds for Text, Image, Audio, Video, and Fusion engines.
* **`FR-SYS-003`** `[Implemented]`: The system SHALL execute warmup inference benchmarks on backend initialization to establish baseline latency measurements without waiting for the first user request.
* **`FR-SYS-004`** `[Implemented]`: The system SHALL expose `GET /api/v1/demo-samples/metadata` serving pre-curated diagnostic demonstration samples.
* **`FR-SYS-005`** `[Implemented]`: The system SHALL serve demo sample payloads via `GET /api/v1/demo-samples/file/{modality}/{label}/{filename}` with canonical path containment checks to prevent path traversal attacks.

---

## 11. Error Handling & Fault Tolerance Requirements

* **`FR-ERR-001`** `[Implemented]`: The system SHALL intercept `RequestValidationError` and return a standardized JSON error response with `HTTP 422 Unprocessable Content`:
  ```json
  {
    "success": false,
    "error": {
      "code": "INVALID_REQUEST",
      "message": "Validation error in request parameters.",
      "details": []
    }
  }
  ```
* **`FR-ERR-002`** `[Implemented]`: If neural network checkpoint weights are missing on disk, `model_manager.initialize()` SHALL invoke `init_checkpoints.py` to auto-provision and serialize default architecture models rather than crashing.
* **`FR-ERR-003`** `[Implemented]`: If a corrupt or unreadable image/audio/video file is submitted, the system SHALL return `HTTP 400 Bad Request` with error code `PROCESSING_ERROR` and a descriptive message.
* **`FR-ERR-004`** `[Implemented]`: All uploaded temporary files SHALL be deleted in a `finally:` block immediately after feature processing completes.

---

## 12. Non-Functional Requirements (NFR)

### 12.1 Performance Requirements (NFR-PERF)
* **`NFR-PERF-001`** `[Implemented]`: Text stylometric analysis SHALL complete in $\le 10\text{ ms}$ on standard multi-core CPU.
* **`NFR-PERF-002`** `[Implemented]`: Image deepfake inference + ELA forensics SHALL complete in $\le 500\text{ ms}$ on CPU.
* **`NFR-PERF-003`** `[Implemented]`: Audio feature extraction and MLP inference SHALL complete in $\le 3000\text{ ms}$ for a 30-second audio clip.
* **`NFR-PERF-004`** `[Implemented]`: Video 16-frame sampling and drift inference SHALL complete in $\le 3500\text{ ms}$.
* **`NFR-PERF-005`** `[Implemented]`: Multimodal fusion calculation SHALL complete in $\le 5\text{ ms}$.

### 12.2 Security & Privacy Requirements (NFR-SEC)
* **`NFR-SEC-001`** `[Implemented]`: Passwords SHALL never be logged, transmitted in plaintext, or stored unhashed.
* **`NFR-SEC-002`** `[Implemented]`: The system SHALL enforce Zero Media Retention: user uploaded media files SHALL NOT be permanently retained on disk after analysis completion.
* **`NFR-SEC-003`** `[Implemented]`: JWT secret keys SHALL be loaded from environment variables and fail safely (`ValueError`) in production environments if not defined.
* **`NFR-SEC-004`** `[Implemented]`: All database queries SHALL strictly enforce user-level data isolation via `user_id` filtering.

### 12.3 Reliability & Availability (NFR-REL)
* **`NFR-REL-001`** `[Implemented]`: The backend API SHALL maintain a 99.5% uptime during standard academic evaluation sessions.
* **`NFR-REL-002`** `[Implemented]`: Failure of a single modality during a multimodal scan SHALL produce an informative error payload without crashing other active requests.

### 12.4 Software Quality & Maintainability (NFR-TEST)
* **`NFR-TEST-001`** `[Implemented]`: The PyTest test suite (`backend/tests/`) SHALL execute with a 100% pass rate across all 45 unit and integration tests.
* **`NFR-TEST-002`** `[Implemented]`: The frontend application SHALL pass TypeScript compilation (`tsc && vite build`) with zero type errors.

---

## 13. Verification Traceability Matrix

| Requirement ID | Module / Component | Verification Method | Automated Test Reference |
|---|---|---|---|
| **`FR-IMG-001..007`** | Image Detection Engine | Automated Integration Test | `backend/tests/test_multimodal_and_models.py::test_image_detection_forensic_artifacts` |
| **`FR-AUD-001..006`** | Audio Detection Engine | Automated Integration Test | `backend/tests/test_multimodal_and_models.py::test_audio_detection_forensic_artifacts` |
| **`FR-VID-001..006`** | Video Detection Engine | Automated Integration Test | `backend/tests/test_multimodal_and_models.py::test_video_detection` |
| **`FR-TXT-001..006`** | Text Stylometric Engine | Automated Unit Test | `backend/tests/test_api.py::test_detect_text_valid` |
| **`FR-FUS-001..005`** | Multimodal Fusion Engine | Mathematical & Unit Test | `backend/tests/test_phase6_hardening.py::test_multimodal_detection_all_combinations` |
| **`FR-AUTH-001..007`** | Authentication Engine | Automated End-to-End Test | `backend/tests/test_auth.py::test_register_and_login_success` |
| **`FR-DB-001..004`** | SQLite Relational DB | Automated ORM Test | `backend/tests/test_phase6_hardening.py::test_history_and_reports_user_isolation` |
| **`FR-PROV-001..003`** | Cryptographic Provenance | Hash Parity Verification | `backend/tests/verify_integrity.py::test_pipeline_integrity` |
| **`FR-SYS-001..005`** | Health & Diagnostics | Dynamic Endpoint Validation | `backend/tests/test_phase5_health.py::test_health_endpoint_dynamic_schema` |

---

## 14. Academic Limitations & Future Requirements

### 14.1 Known Limitations
1. **Facial Domain Boundary**: The image model (`EfficientNetV2-S`) is trained primarily on human facial structures; non-facial diffusion images (e.g. landscape textures) may produce uncertain confidence values.
2. **Acoustic Noise Interference**: Uncontrolled background ambient noise can artificially elevate spectral flatness, requiring forensic analysts to cross-reference HPSS harmonic consistency.
3. **Absence of Temporal rPPG**: Video detection uses 2D frame sampling and variance drift rather than remote photoplethysmography (rPPG) biological pulse tracking.

### 14.2 Future Requirements
* **`FR-FUT-001`** `[Planned - v2.0]`: Cross-attention feature-level multimodal latent transformer fusion.
* **`FR-FUT-002`** `[Planned - v2.0]`: 3D Video Vision Transformer (ViViT) spatiotemporal architecture.
* **`FR-FUT-003`** `[Planned - v2.1]`: Biological blood volume pulse (rPPG) facial extraction pipeline.
* **`FR-FUT-004`** `[Planned - v2.1]`: Digitally signed QR code embedding for instant public verification of exported PDF reports.
