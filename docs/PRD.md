# Product Requirements Document (PRD)

## AUTHENTIQ AI — Multimodal Content Forensics & Authenticity Detection Platform

---

### Document Control Metadata
* **Document Version:** 1.0.0
* **Status:** Approved / Active Repository Baseline
* **Platform Category:** Academic Multimodal AI & Content Forensics System
* **Target Audience:** Academic Evaluators, Forensic Analysts, Machine Learning Engineers, Security Researchers

---

## 1. Executive Summary & Problem Statement

### 1.1 Problem Statement
The rapid democratization of generative artificial intelligence—including diffusion-based text-to-image synthesis, neural speech vocoders (neural text-to-speech, voice cloning), generative video pipelines, and large language models (LLMs)—has lowered the barrier to producing photorealistic and acoustically convincing digital forgeries. 

Traditional single-modality detection systems exhibit significant vulnerabilities in real-world scenarios:
1. **Siloed Inspection**: Real-world deception rarely occurs in isolation; manipulated videos often combine synthetic audio tracks, face-swapped visuals, and deceptive textual captions. Single-modality detectors fail to analyze cross-media dependencies.
2. **Black-Box Opacity**: Many commercial deep learning detectors output an opaque probability score without providing granular, interpretable forensic evidence that can withstand investigative or academic scrutiny.
3. **Rigid Bias on Incomplete Data**: Naive multimodal fusion architectures often assign zero-scores to missing modalities, heavily penalizing or skewing the overall authenticity assessment when only partial media is submitted.
4. **Fabrication of Provenance**: Many prototypes lack cryptographic data integrity, failing to establish tamper-evident chain-of-custody tracking from uploaded binary payload to exported forensic report.

### 1.2 System Overview
**AUTHENTIQ AI** is an academic multimodal AI platform engineered to detect synthetic and manipulated digital content across four distinct modalities: **Text, Image, Audio, and Video**. The platform computes modality-specific authenticity confidence scores and extracts genuine computational forensic indicators (e.g., Error Level Analysis, acoustic spectral moments, harmonic energy distribution, spatial-temporal drift, linguistic entropy). 

The individual modality outputs are integrated via a **Dynamic Decision-Level Weighted Fusion Engine** that mathematically normalizes active modality weights ($\sum w_i^{\text{norm}} = 1.0$). Every uploaded file is cryptographically hashed with SHA-256 to ensure end-to-end provenance integrity from ingestion to PDF report generation.

---

## 2. Project Objectives

1. **Multi-Modality Screening**: Deliver dedicated analysis engines for Text, Image, Audio, Video, and Multimodal combinations within a unified, responsive interface.
2. **Explainable Dual-Layer Forensics**: Accompany every machine learning prediction with genuine, transparent forensic signal measurements rather than uninterpretable black-box scores.
3. **Dynamic Multimodal Decision Fusion**: Provide an adaptive fusion mechanism that dynamically reweights confidence scores based on available inputs without penalizing omitted modalities.
4. **Cryptographic Chain of Custody**: Guarantee tamper-evident data provenance by computing binary SHA-256 hashes on upload and preserving exact metric parity across database records, report views, and exported PDFs.
5. **Academic & Research Integrity**: Maintain strict transparency regarding model architectures, empirical test benchmarks, heuristic vs deep-learning boundaries, and real-world limitations.

---

## 3. Target Users & User Personas

### 3.1 Primary User Groups
1. **Academic Researchers & Peer Evaluators**: Computer science, machine learning, and digital media researchers evaluating multimodal deepfake detection benchmarks and forensic pipelines.
2. **Digital Forensic Analysts & Fact-Checkers**: Journalists, media integrity officers, and content moderators screening user-generated media for synthetic generation or tampering.
3. **Educators & Students**: Academic audiences studying AI safety, generative media forensics, and decision-level ensemble architectures.

### 3.2 User Personas

```text
┌──────────────────────────────────────────┬──────────────────────────────────────────┐
│ Persona A: Dr. Aris Thorne               │ Persona B: Elena Vance                   │
│ Role: Academic Peer Reviewer / Professor │ Role: Digital Media Fact-Checker         │
├──────────────────────────────────────────┼──────────────────────────────────────────┤
│ Needs:                                   │ Needs:                                   │
│ • Inspect true model performance metrics │ • Rapid multi-file triage capability     │
│ • Verify algorithmic fusion mechanics    │ • Clear distinction between real & fake  │
│ • Validate transparent heuristic text    │ • Downloadable tamper-evident PDF reports│
│   forensics vs neural image/audio heads  │ • Interactive demo sample verification   │
│ Pain Points:                             │ Pain Points:                             │
│ • Unsubstantiated 99% accuracy claims    │ • Complex command-line tools             │
│ • Black-box outputs lacking explainability│ • Inability to analyze mixed audio+video │
└──────────────────────────────────────────┴──────────────────────────────────────────┘
```

---

## 4. System Architecture & Component Mapping

```text
                        ┌──────────────────────────────────────────┐
                        │   React 18 + TypeScript + Vite Client    │
                        │    (Tailwind CSS, Lucide Icons, jsPDF)   │
                        └────────────────────┬─────────────────────┘
                                             │ Bearer JWT (HS256)
                                             ▼
                        ┌──────────────────────────────────────────┐
                        │       FastAPI ASGI Web Application       │
                        │        (Uvicorn, Pydantic V2)            │
                        └──────┬───────┬───────┬───────┬─────┬─────┘
                               │       │       │       │     │
                 ┌─────────────┘       │       │       │     └─────────────┐
                 ▼                     ▼       ▼       ▼                   ▼
          ┌─────────────┐       ┌─────────────┐ ┌─────────────┐     ┌─────────────┐
          │ Text Engine │       │Image Engine │ │Audio Engine │     │Video Engine │
          │(Linguistic) │       │(EfficientNet│ │ (AudioMLP   │     │ (16-Frame   │
          │             │       │   V2-S)     │ │ 26 Librosa) │     │  Sampler)   │
          └──────┬──────┘       └──────┬──────┘ └──────┬──────┘     └──────┬──────┘
                 │                     │               │                   │
                 └───────────────┬─────┴───────────────┴───────────────────┘
                                 ▼
                 ┌─────────────────────────────┐
                 │ Dynamic Fusion Engine (Sum=1│
                 └───────────────┬─────────────┘
                                 │
                                 ▼
                 ┌─────────────────────────────┐
                 │ SQLAlchemy Relational DB    │
                 │ (SQLite: Users, Scans, Reps)│
                 └─────────────────────────────┘
```

---

## 5. Core Detection Engine Specifications

### 5.1 Image Forensics Engine
* **Classification Architecture:** Fine-tuned PyTorch `EfficientNetV2-S` (`torchvision.models.efficientnet_v2_s`) transfer learning backbone with a 2-class linear classification head (`Linear(1280, 2)`).
* **Input Preprocessing:** Resize to `224 × 224 RGB`, tensor conversion, normalized using ImageNet standard parameters ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$).
* **Class Mapping:** `0: REAL`, `1: FAKE`.
* **Empirical Test Metrics (307 Held-Out Samples from Real/Fake Face Dataset):**
  * **Test Accuracy:** `52.44%`
  * **Fake Recall:** `72.22%` *(Prioritizes sensitivity to flag synthetic anomalies)*
  * **Precision (Fake):** `49.52%`
  * **F1-Score (Fake):** `58.76%`
  * **ROC-AUC:** `0.5826`
* **Computational Forensic Signals:**
  1. **Error Level Analysis (ELA):** Measures spatial quantization variance after controlled in-memory JPEG recompression at $Q=90$ ($\Delta = |I_{\text{orig}} - I_{\text{recomp}}|$).
  2. **High-Frequency Spatial Residual Analysis:** Gaussian high-pass filter ($\sigma=2$) measuring spatial edge gradient density and high-frequency energy.
  3. **2D Spatial Noise Residual:** $3 \times 3$ median filter residual computing sensor noise floor RMS variance.

### 5.2 Audio Forensics Engine
* **Classification Architecture:** 3-layer PyTorch Multi-Layer Perceptron (AudioMLP):
  $$\text{Linear}(26, 128) \to \text{BatchNorm1d} \to \text{ReLU} \to \text{Dropout}(0.3) \to \text{Linear}(128, 64) \to \text{BatchNorm1d} \to \text{ReLU} \to \text{Dropout}(0.3) \to \text{Linear}(64, 2)$$
* **Feature Extraction:** 26 continuous acoustic features via `librosa` ($sr=22050\text{ Hz}$, duration $\le 30\text{s}$):
  * Spectral: `chroma_stft`, `rms`, `spectral_centroid`, `spectral_bandwidth`, `rolloff`, `zero_crossing_rate`
  * Cepstral: `mfcc1` through `mfcc20`
* **Preprocessor:** Scikit-learn `StandardScaler` (`models/audio/preprocessor/scaler.pkl`).
* **Empirical Test Metrics (1,767 Held-Out Samples from LibriSpeech + Neural TTS):**
  * **Test Accuracy:** `99.49%`
  * **Test Precision (Fake):** `99.44%`
  * **Test Recall (Fake):** `99.55%`
  * **Test F1-Score (Fake):** `99.49%`
  * **ROC-AUC:** `0.9985`
* **Computational Forensic Signals:**
  1. **Acoustic Spectral Distribution:** Continuous spectral centroid, spectral bandwidth, spectral rolloff ($85\%$), zero-crossing rate, and spectral flatness (tonality vs. vocoder noise).
  2. **Harmonic Consistency Analysis:** Harmonic-Percussive Source Separation (HPSS) calculating the Harmonic Energy Ratio ($\frac{\sum y_{\text{harm}}^2}{\sum y_{\text{harm}}^2 + \sum y_{\text{perc}}^2} \times 100\%$).

### 5.3 Video Forensics Engine
* **Pipeline Architecture:** Algorithmic Spatial-Temporal Analyzer utilizing OpenCV `VideoCapture` uniform sampling of $N=16$ equidistant frames.
* **Frame Inference:** Each sampled frame is passed through the `ImageModelService` (EfficientNetV2-S).
* **Prediction-Drift Analysis:** Computes the inter-frame standard deviation:
  $$\sigma_{\text{drift}} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}(s_i - \bar{s})^2}$$
* **Score Formulation:**
  $$\text{Video Fake Score} = 0.70 \times \text{Mean}(s_i) + 0.30 \times \text{Max}(s_i)$$
* **Computational Forensic Signals:**
  * Sampled Frame Spatial Consistency across 16 frames.
  * Temporal Prediction Drift percentage.

### 5.4 Text Forensics Engine
* **Classification Architecture:** Transparent Linguistic and Stylometric Forensic Rule Engine (`backend/app/ml/text_model.py`).
* **Implementation Note:** Does not utilize a fine-tuned transformer; explicitly designed as a transparent rule engine.
* **Evaluated Stylometric Metrics:**
  1. **Shannon Token Entropy:** Evaluates lexical diversity and predictability:
     $$H = -\sum_{i=1}^{K} P(w_i) \log_2 P(w_i)$$
  2. **Cadence & Sentence Burstiness:** Ratio of standard deviation of sentence lengths to mean sentence length.
  3. **Formulaic AI Discourse Markers:** Detects density of stock AI conversational markers (*"in conclusion"*, *"testament to"*, *"delve into"*, *"pivotal role"*, etc.).

---

## 6. Mathematical Specification: Dynamic Multimodal Fusion

### 6.1 Base Weight Matrix
The system establishes default empirical weights across modalities:
* Text Base Weight ($w_{\text{text}}$): `0.20`
* Image Base Weight ($w_{\text{image}}$): `0.25`
* Audio Base Weight ($w_{\text{audio}}$): `0.20`
* Video Base Weight ($w_{\text{video}}$): `0.35`

### 6.2 Normalization Proof
For any active subset of modalities $\mathcal{A} \subseteq \{\text{text}, \text{image}, \text{audio}, \text{video}\}$ where $|\mathcal{A}| \ge 1$:

$$w_i^{\text{norm}} = \frac{w_i}{\sum_{k \in \mathcal{A}} w_k} \quad \forall i \in \mathcal{A}$$

$$\sum_{i \in \mathcal{A}} w_i^{\text{norm}} = \sum_{i \in \mathcal{A}} \frac{w_i}{\sum_{k \in \mathcal{A}} w_k} = \frac{\sum_{i \in \mathcal{A}} w_i}{\sum_{k \in \mathcal{A}} w_k} = 1.000$$

### 6.3 Combinatorial Weight Resolution Table

| Modality Combination | Active Subset ($\mathcal{A}$) | Raw Weight Sum | Normalized Weight Vector ($w^{\text{norm}}$) | Normalized Sum |
|:---|:---|:---:|:---|:---:|
| **Single Modality (Text)** | `{text}` | `0.20` | `text: 1.000` | **1.000** |
| **Single Modality (Image)** | `{image}` | `0.25` | `image: 1.000` | **1.000** |
| **Single Modality (Audio)** | `{audio}` | `0.20` | `audio: 1.000` | **1.000** |
| **Single Modality (Video)** | `{video}` | `0.35` | `video: 1.000` | **1.000** |
| **Dual (Text + Image)** | `{text, image}` | `0.45` | `text: 0.444, image: 0.556` | **1.000** |
| **Dual (Text + Audio)** | `{text, audio}` | `0.40` | `text: 0.500, audio: 0.500` | **1.000** |
| **Dual (Image + Audio)** | `{image, audio}` | `0.45` | `image: 0.556, audio: 0.444` | **1.000** |
| **Tri-Modal (Text + Image + Audio)** | `{text, image, audio}` | `0.65` | `text: 0.308, image: 0.385, audio: 0.308` | **1.000** |
| **Quad-Modal (All Active)** | `{text, image, audio, video}` | `1.00` | `text: 0.200, image: 0.250, audio: 0.200, video: 0.350` | **1.000** |

### 6.4 Verdict Resolution Thresholds
$$\text{Verdict} = \begin{cases} 
\text{Likely Manipulated / AI-Generated} & \text{if } S_{\text{fused}} \ge \theta_{\text{confidence}} \\
\text{Authentic} & \text{if } S_{\text{fused}} \le (100.0 - \theta_{\text{confidence}}) \\
\text{Uncertain} & \text{otherwise}
\end{cases}$$
*(Default confidence threshold $\theta_{\text{confidence}} = 75.0\%$)*.

---

## 7. Existing Features vs. Planned Features

### 7.1 Implementation Status Matrix

| Module | Feature / Capability | Status | Verification Reference |
|---|---|:---:|---|
| **Auth** | Email / Password Registration & Login (bcrypt) | **Implemented** | `app/api/routes/auth.py` |
| **Auth** | Google OAuth via Firebase Popup & Cryptographic RS256 Verification | **Implemented** | `app/api/routes/auth.py:verify_google_token` |
| **Auth** | JWT Session Management & Route Protection | **Implemented** | `app/core/security.py` |
| **Engine** | Image Deepfake Detection (EfficientNetV2-S PyTorch) | **Implemented** | `app/ml/image_model.py` |
| **Engine** | Image Forensics (ELA, High-Pass Spatial, Noise Floor RMS) | **Implemented** | `app/services/image_service.py` |
| **Engine** | Audio Voice Clone Detection (AudioMLP 26-Feature) | **Implemented** | `app/ml/audio_model.py` |
| **Engine** | Audio Forensics (Spectral Centroid/Bandwidth/Rolloff, HPSS) | **Implemented** | `app/services/audio_service.py` |
| **Engine** | Video 16-Frame Uniform Sampling & Drift Inference | **Implemented** | `app/ml/video_model.py` |
| **Engine** | Text Linguistic Forensics (Entropy, Burstiness, AI Markers) | **Implemented** | `app/ml/text_model.py` |
| **Engine** | Dynamic Decision-Level Fusion Engine ($\sum w = 1.0$) | **Implemented** | `app/services/fusion_service.py` |
| **Database** | SQLite Relational Schema (Users, PredictionHistory, Reports) | **Implemented** | `app/models/db_models.py` |
| **Integrity** | Binary Upload Chunked SHA-256 Checksum Calculation | **Implemented** | `app/utils/file_utils.py` |
| **Integrity** | End-to-End Metric Parity (Analysis $\to$ DB $\to$ Reports $\to$ PDF) | **Implemented** | `backend/tests/verify_integrity.py` |
| **Health** | Live Dynamic Engine Latency Benchmark & Health Check API | **Implemented** | `app/api/routes/health.py` |
| **Samples** | Pre-curated Real/Fake Demo Sample Serving Library | **Implemented** | `demo_samples/metadata.json` |
| **UI** | Interactive Multimodal Forensic Dashboard (React + TS + Vite) | **Implemented** | `frontend/src/pages/` |
| **UI** | Client-Side Cryptographic PDF Forensic Report Exporter | **Implemented** | `frontend/src/pages/Reports.tsx` |
| **UI** | Dynamic Sample Selector & Auto-Fill Component | **Implemented** | `frontend/src/components/DemoSampleSelector.tsx` |
| **Engine** | Feature-Level Latent Cross-Attention Transformer Fusion | **Planned** | Out-of-scope for v1.0 |
| **Engine** | 3D Spatiotemporal Video Neural Network (e.g. Video Vision Transformer) | **Planned** | Out-of-scope for v1.0 |
| **Engine** | Fine-Tuned Domain LLM for Multilingual Stylometry | **Planned** | Out-of-scope for v1.0 |
| **Infrastructure** | Multi-GPU Distributed Batch Inference Worker Queue | **Planned** | Future enhancement |

---

## 8. API Endpoint Inventory (Backend `v1`)

```text
Authentication & User Lifecycle
├── POST /api/v1/auth/register          -> Register new analyst with email/pass
├── POST /api/v1/auth/login             -> Acquire JWT bearer access token
├── POST /api/v1/auth/google            -> Exchange Firebase Google ID token
└── GET  /api/v1/auth/me                -> Retrieve authenticated user session

Detection Workspaces
├── POST /api/v1/detect/text            -> Linguistic & stylometric analysis
├── POST /api/v1/detect/image           -> EfficientNetV2-S + ELA / Noise analysis
├── POST /api/v1/detect/audio           -> AudioMLP 26-feature + HPSS analysis
├── POST /api/v1/detect/video           -> 16-frame uniform sampler + drift
└── POST /api/v1/detect/multimodal      -> Dynamic decision-level fusion

Reporting & Historical Provenance
├── GET  /api/v1/history                -> User-isolated forensic scan logs
├── DELETE /api/v1/history/{id}         -> Delete specific scan record
├── GET  /api/v1/reports                -> User-isolated cryptographic reports
├── POST /api/v1/reports                -> Generate new report from scan record
└── DELETE /api/v1/reports/{id}         -> Delete forensic report record

System Health, Settings & Demonstration
├── GET  /api/v1/health                 -> Operational readiness & live latencies
├── GET  /api/v1/system/status          -> Engine diagnostic summaries
├── GET  /api/v1/settings               -> User-level sensitivity threshold
├── PUT  /api/v1/settings               -> Update user confidence threshold
├── GET  /api/v1/demo-samples/metadata  -> Serve pre-curated demo catalog
└── GET  /api/v1/demo-samples/file/{mod}/{lbl}/{fn} -> Serve demo file payload
```

---

## 9. Functional User Stories

### US-01: Multimodal Investigation
* **As an** investigative analyst,
* **I want to** submit a video clip alongside its associated audio track and caption text,
* **So that** the system evaluates all three modalities simultaneously and provides a unified authenticity score without failing if one media type is absent.

### US-02: Explainable Forensic Verification
* **As an** academic researcher,
* **I want to** view individual artifact scores (such as JPEG Error Level Analysis, Spectral Flatness, and Cadence Burstiness),
* **So that** I can interpret and defend why a given file was flagged as synthetic.

### US-03: Cryptographic Report Generation
* **As a** digital forensics fact-checker,
* **I want to** generate and download a PDF forensic dossier containing the file's SHA-256 hash, verdict, model confidence score, and timestamp,
* **So that** I have tamper-evident documentation for peer review or legal validation.

### US-04: Interactive System Health Monitoring
* **As a** systems administrator,
* **I want to** query the `/health` and `/system/status` endpoints,
* **So that** I can monitor whether individual neural weights are loaded in memory and observe real runtime latency measurements in milliseconds.

---

## 10. Non-Functional Requirements & Success Metrics

### 10.1 Performance & Latency Benchmarks
* **Text Inference:** Average execution latency $\le 10\text{ ms}$ on standard CPU.
* **Image Inference:** Average execution latency $\le 350\text{ ms}$ on CPU ($< 50\text{ ms}$ on CUDA).
* **Audio Inference:** Average execution latency $\le 2000\text{ ms}$ (including full Librosa 22050Hz feature extraction & HPSS decomposition).
* **Video Inference:** Average execution latency $\le 2500\text{ ms}$ for 16-frame uniform decoding and inference.
* **Multimodal Fusion:** Aggregation latency $\le 5\text{ ms}$.

### 10.2 Reliability & Fault Tolerance
* **Zero-Crash Lifespan:** Missing neural network checkpoint files must auto-provision standard binary architecture models via `init_checkpoints.py` on startup rather than crashing the ASGI server.
* **Graceful Degradation:** If an individual modality fails during processing, the API must return descriptive error payloads (`HTTP 400`/`HTTP 422`/`HTTP 503`) without taking down the server.

### 10.3 Test Coverage & Quality Assurance
* **PyTest Test Suite:** Mandatory 100% pass rate across the 45 automated test cases in `backend/tests/`.
* **Frontend TypeScript Build:** Zero compiler warnings/errors under `tsc && vite build`.

---

## 11. Security, Privacy & Compliance Requirements

1. **Cryptographic Provenance (SHA-256)**: Every uploaded file is digested chunk-by-chunk using `hashlib.sha256()` at ingestion time. This hash is permanently bound to the `PredictionHistory` and `ForensicReport` records.
2. **Ephemeral File Storage (Zero Retention Policy)**: Uploaded media files are stored in temporary directory paths during execution and guaranteed to be deleted in a `finally:` block immediately after feature extraction.
3. **Password Security**: Passwords stored using industry-standard `bcrypt` hashing with salt rounds.
4. **JWT Security**: Session tokens are signed using `HS256` with environment-injected `JWT_SECRET`.
5. **Path Traversal Protection**: Demo sample serving endpoints resolve absolute canonical paths and verify directory containment, rejecting directory traversal attempts (`..`).
6. **User Isolation**: Database queries enforce strict `user_id` filtering on all history and report retrieval endpoints.

---

## 12. Academic Integrity, Risks & Limitations

### 12.1 Explicit Academic Disclaimers
* **No Universal Detection Guarantee:** AUTHENTIQ AI does **not** claim to detect every deepfake or synthetic file. Generative models (e.g. Midjourney v6, Sora, advanced voice clones) constantly evolve new generative distributions that may evade fixed classification boundaries.
* **Dataset Domain Specificity:**
  * The Image Model was evaluated against facial manipulation datasets; performance on non-facial synthetic graphic scenes may vary.
  * The Audio Model demonstrates high accuracy on LibriSpeech + Neural TTS benchmarks; heavily noisy or reverberant authentic field audio may exhibit higher false-positive rates due to elevated spectral flatness.
* **Heuristic Text Engine Boundary:** The text detection engine evaluates stylometric anomalies and entropy; it does not claim to be a fine-tuned transformer language model.

### 12.2 Risk Mitigation
* **Uncertain Verdict Region:** Confidence scores falling between $(100 - \theta)\%$ and $\theta\%$ are explicitly resolved as **`Uncertain`** to prevent false confidence in marginal predictions.
* **Multi-Evidence Cross-Verification:** Analysts are instructed to interpret model predictions in conjunction with computational forensic signals (ELA, HPSS, noise floor) rather than relying exclusively on a single percentage score.

---

## 13. Acceptance Criteria

| Criteria ID | Category | Requirement Description | Verification Method |
|---|---|---|---|
| **AC-01** | Multi-Modality | All 4 single-modality endpoints return valid confidence scores and artifact arrays. | `pytest backend/tests/test_api.py` |
| **AC-02** | Fusion | Dynamic fusion mathematically resolves active weights to sum to 1.0. | `pytest backend/tests/test_multimodal_and_models.py` |
| **AC-03** | Health | System health endpoint dynamically returns 100% health score when all 5 engines are ready. | `python scratch/verify_phase5.py` |
| **AC-04** | Integrity | Generated reports match original scan file hash, score, and verdict with 100% parity. | `backend/tests/verify_integrity.py` |
| **AC-05** | Auth | Firebase Google ID tokens and standard Email/Password JWT sessions succeed. | `pytest backend/tests/test_auth.py` |
| **AC-06** | Frontend | Frontend production bundle builds cleanly without TypeScript or packaging errors. | `npm run build` |

---

## 14. Future Enhancements & Roadmap

1. **Feature-Level Latent Attention Fusion (v2.0)**: Transition from decision-level late fusion to multimodal cross-attention latent space embeddings.
2. **3D Spatiotemporal Convolutional Networks (v2.0)**: Replace uniform 2D frame sampling with 3D CNN or Video Vision Transformer (ViViT) architectures to capture subtle facial pulse (rPPG) and micro-expression anomalies.
3. **PRNU Sensor Fingerprinting (v2.1)**: Upgrade noise residual statistics to genuine Photo-Response Non-Uniformity (PRNU) camera sensor hardware attribution.
4. **Exportable Cryptographic Verification QR Codes (v2.1)**: Embed signed public verification links into exported PDF reports for instant third-party validation.
