# UI/UX Specification Document

## AUTHENTIQ AI — Multimodal Content Forensics & Authenticity Detection Platform

---

### Document Control Metadata
* **Document Identifier:** UIUX-AUTHQ-2026-V1
* **Version:** 1.0.0
* **Status:** Active / Repository Baseline UI/UX Specification
* **Implementation Target:** React 18 + TypeScript + Vite Single Page Application
* **Audience:** Frontend Engineers, UI/UX Designers, Forensic Analysts, QA Evaluators, Security Compliance Officers

---

## Table of Contents
1. [Design Philosophy](#1-design-philosophy)
2. [User Journey](#2-user-journey)
3. [Navigation Architecture](#3-navigation-architecture)
4. [Page Structure & Global Shell](#4-page-structure--global-shell)
5. [Dashboard UI Specification](#5-dashboard-ui-specification)
6. [Authentication Screens](#6-authentication-screens)
7. [Detection Interface Framework](#7-detection-interface-framework)
8. [Text Analysis UI](#8-text-analysis-ui)
9. [Image Analysis UI](#9-image-analysis-ui)
10. [Audio Analysis UI](#10-audio-analysis-ui)
11. [Video Analysis UI](#11-video-analysis-ui)
12. [Multimodal Analysis UI](#12-multimodal-analysis-ui)
13. [Results Screen Architecture](#13-results-screen-architecture)
14. [Authenticity Score Presentation](#14-authenticity-score-presentation)
15. [Modality-Level Results Presentation](#15-modality-level-results-presentation)
16. [Confidence / Probability Presentation](#16-confidence--probability-presentation)
17. [Explainability & Forensic Evidence Presentation](#17-explainability--forensic-evidence-presentation)
18. [Loading States & Progressive Feedback](#18-loading-states--progressive-feedback)
19. [Error States & Network Exception UX](#19-error-states--network-exception-ux)
20. [Empty States & First-Time User Experience](#20-empty-states--first-time-user-experience)
21. [Unsupported File States & Validation Alerts](#21-unsupported-file-states--validation-alerts)
22. [Model-Unavailable & Degraded States](#22-model-unavailable--degraded-states)
23. [Responsive Design & Breakpoints](#23-responsive-design--breakpoints)
24. [Accessibility & WCAG Compliance](#24-accessibility--wcag-compliance)
25. [Typography System](#25-typography-system)
26. [Color Palette & Theme Tokens](#26-color-palette--theme-tokens)
27. [Spacing, Grid & Elevation Tokens](#27-spacing-grid--elevation-tokens)
28. [Component Hierarchy & Inventory](#28-component-hierarchy--inventory)
29. [Forms & Input Design](#29-forms--input-design)
30. [Client-Side & Server-Side Validation](#30-client-side--server-side-validation)
31. [User Feedback & Toast Systems](#31-user-feedback--toast-systems)
32. [Security, Privacy & Zero-Retention UX](#32-security-privacy--zero-retention-ux)
33. [Print & PDF Export Behavior](#33-print--pdf-export-behavior)
34. [Acceptance Criteria](#34-acceptance-criteria)

---

## 1. Design Philosophy

**AUTHENTIQ AI** is engineered with a **Cybersecurity & Digital Forensics** visual language tailored for investigative clarity, trust, non-repudiation, and low cognitive load.

### 1.1 Core Aesthetic Axioms
1. **Investigative Clarity & Low Cognitive Fatigue**: High-density forensic data is organized into modular glassmorphic cards with distinct hierarchical typography, eliminating visual clutter during extensive multi-hour triage sessions.
2. **Dual-Theme High Contrast**: Full native support for **Dark Mode** (deep navy `#070D19` with electric blue accents `#3B82F6`) and **Light Mode** (clean ice-slate `#F4F8FC` with royal cobalt `#1D70F5`), strictly satisfying WCAG 2.1 AA contrast requirements ($\ge 4.5:1$ for normal text).
3. **Transparent Evidence Presentation**: Model probabilities are never displayed in isolation as opaque black-box numbers; they are systematically paired with human-interpretable forensic indicators (e.g., JPEG ELA quantization deltas, spectral flatness, zero-crossing rates, sentence burstiness, frame-to-frame drift).
4. **Immediate Kinetic Feedback**: Interactive dropzones, loading spinners (`lucide-react`), animated health gauges, pulsing feature extraction badges, and micro-hover transitions provide continuous real-time feedback during heavy model inferences.

---

## 2. User Journey

```mermaid
graph TD
    A[Unauthenticated Visitor] -->|Access /login| B(Login & Onboarding)
    B -->|Password / Google OAuth / Demo 1-Click| C[Protected Dashboard /dashboard]
    C --> D{Choose Forensic Workflow}
    
    D -->|Single Modality| E1[Text Detection /detect/text]
    D -->|Single Modality| E2[Image Detection /detect/image]
    D -->|Single Modality| E3[Audio Detection /detect/audio]
    D -->|Single Modality| E4[Video Detection /detect/video]
    D -->|Multi-Asset Ensemble| E5[Multimodal Analysis /analysis/multimodal]
    
    E1 --> F[Inspect Results & Artifacts]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    
    F -->|1-Click Certify| G[Generate Official Forensic Report]
    G --> H[Forensic Reports Locker /reports]
    H -->|Download Tamper-Evident Dossier| I[Client-Side PDF Export / Print]
    
    C -->|Audit Log| J[Scan History /history]
    J -->|Search / Filter / Export| K[CSV Audit Log Download]
    
    C -->|Configure Platform| L[Settings /settings]
    L -->|Tune Decision Threshold| M[Sensitivity & Zero-Retention Preferences]
```

### 2.1 Primary User Journeys
1. **Journey A: Single-Modality Forensic Scan**:
   - Analyst logs in $\to$ selects engine (Text, Image, Audio, or Video) $\to$ drops file or pastes text (or clicks a demo sample) $\to$ triggers analysis $\to$ inspects verdict, confidence gauge, and forensic artifacts $\to$ clicks "Generate Official Certificate" $\to$ views generated report.
2. **Journey B: Multimodal Cross-Verification**:
   - Analyst navigates to `/analysis/multimodal` $\to$ stages $1$ to $4$ media assets (e.g., video + audio transcript) $\to$ clicks "Run Multimodal Analysis" $\to$ reviews composite score, dynamic normalized weight distribution, individual modality breakdowns, and cross-modal incoherence indicators.
3. **Journey C: Historical Audit Triage**:
   - Analyst searches `/history` using query terms (file name, SHA-256 hash, verdict) $\to$ filters by modality tabs $\to$ inspects metadata modal $\to$ exports full audit trail as CSV.
4. **Journey D: Forensic PDF Dossier Generation**:
   - Analyst visits `/reports` $\to$ opens report $\to$ verifies SHA-256 evidence digest $\to$ clicks "Export PDF" $\to$ receives client-rendered tamper-evident multi-page forensic dossier.

---

## 3. Navigation Architecture

The navigation architecture is structured into a persistent **Sidebar** and a top **Sticky Header** wrapping all protected routes.

```text
┌──────────────────────────────────────────────────────────────────────────────────┐
│ HEADER: [☰] | [🔍 Search analyses...] ⌘K | [🌓 Theme] [⚙️ Settings] [🔔] [👤 Profile]│
├──────────────┬───────────────────────────────────────────────────────────────────┤
│ SIDEBAR      │ MAIN APPLICATION VIEWPORT                                         │
│ ──────────── │ ───────────────────────────────────────────────────────────────── │
│ OVERVIEW     │                                                                   │
│ • Dashboard  │                                                                   │
│ ENGINES      │                        Active Route Outlet                        │
│ • Text       │               (e.g., ImageDetection / History / Reports)          │
│ • Image      │                                                                   │
│ • Audio      │                                                                   │
│ • Video      │                                                                   │
│ • Multimodal │                                                                   │
│ ANALYTICS    │                                                                   │
│ • History    │                                                                   │
│ • Reports    │                                                                   │
│ SYSTEM       │                                                                   │
│ • Settings   │                                                                   │
│ • About      │                                                                   │
│ ──────────── │                                                                   │
│ [v1.0.0 Pro] │                                                                   │
└──────────────┴───────────────────────────────────────────────────────────────────┘
```

### 3.1 Sidebar Structure (`frontend/src/components/Sidebar.tsx`)
* **Brand Logo**: Shield icon with `AUTHENTIQ AI` logo (`Logo.tsx`) and subtitle badge `CONTENT AUTHENTICITY`.
* **Section 1: OVERVIEW**:
  * `Dashboard` (`/dashboard`, icon: `LayoutDashboard`)
* **Section 2: DETECTION ENGINES**:
  * `Text Detection` (`/detect/text`, icon: `FileText`)
  * `Image Detection` (`/detect/image`, icon: `ImageIcon`)
  * `Audio Detection` (`/detect/audio`, icon: `Mic`)
  * `Video Detection` (`/detect/video`, icon: `Video`)
  * `Multimodal Analysis` (`/analysis/multimodal`, icon: `Layers`)
* **Section 3: ANALYTICS**:
  * `History` (`/history`, icon: `History`)
  * `Reports` (`/reports`, icon: `FileSpreadsheet`)
* **Section 4: SYSTEM**:
  * `Settings` (`/settings`, icon: `Settings`)
  * `About` (`/about`, icon: `Info`)
* **Footer Widget**: Displays current engine edition (`Pro Forensic Plan v1.0.0`) with shield icon.

### 3.2 Top Header (`frontend/src/components/Header.tsx`)
* **Mobile Toggle**: Hamburger icon (`Menu`) visible only on viewports $<1024\text{px}$.
* **Global Search Bar**: Input field with `Search` icon and `⌘K` keyboard badge. Submitting routes directly to `/history?q={query}`.
* **Theme Toggle Button (`ThemeToggle.tsx`)**: Sun/Moon toggle switching between `light` and `dark` mode with `localStorage` state persistence.
* **Settings Quick Action**: Direct button routing to `/settings`.
* **Notifications Popover**: Bell icon displaying system health alerts and engine updates.
* **User Profile Menu**: Dropdown displaying analyst name, email, plan tier (`Pro Forensic Plan`), and `Logout` button.

---

## 4. Page Structure & Global Shell

### 4.1 Shell Components (`frontend/src/components/DashboardLayout.tsx`)
* **Container**: Flexbox wrapper (`minHeight: 100vh`, `backgroundColor: var(--bg-app)`).
* **Sidebar**: Fixed width `260px`, transitions into slide-out drawer on tablet/mobile.
* **Main Content Area**: Flexible column with sticky header (`height: 64px`) and scrolling outlet container (`padding: 28px 28px 48px`, max-width `1400px` centered).

### 4.2 Route Hierarchy (`frontend/src/App.tsx`)
```text
/ (Navigate to /login)
├── /login ── Public Authentication Route (Login.tsx)
└── (ProtectedRoute wrapped in DashboardLayout.tsx)
    ├── /dashboard ────────────── Dashboard.tsx
    ├── /detect/text ──────────── TextDetection.tsx
    ├── /detect/image ─────────── ImageDetection.tsx
    ├── /detect/audio ─────────── AudioDetection.tsx
    ├── /detect/video ─────────── VideoDetection.tsx
    ├── /analysis/multimodal ──── MultimodalAnalysis.tsx
    ├── /history ──────────────── History.tsx
    ├── /reports ──────────────── Reports.tsx
    ├── /settings ─────────────── Settings.tsx
    └── /about ────────────────── About.tsx
```

---

## 5. Dashboard UI Specification

### 5.1 Screen Definition: Dashboard (`frontend/src/pages/Dashboard.tsx`)
* **Purpose**: Central command center providing instant engine telemetry, quick analysis triggers, live scan history, and platform documentation access.
* **Components**:
  * `Hero.tsx`: Welcome banner with action buttons and animated detection score breakdown preview.
  * `AnalysisCardsSection.tsx`: 5 cards launching Text, Image, Audio, Video, and Multimodal detection.
  * `RecentAnalyses.tsx`: Tabular overview of recent scans with verdict badges, confidence scores, and timestamps.
  * `SystemOverview.tsx`: Circular system health gauge with per-engine operational status badges.
  * `QuickActions.tsx`: 4 shortcut cards (Generate Report, Evidence Locker, View History, Model Info).
  * `PrivacyBanner.tsx`: Zero-retention compliance and encryption banner.
  * `HowItWorksModal.tsx`: Interactive 4-step modal explaining the forensic pipeline with tabbed guides.
* **Inputs**: Search terms, quick action clicks, engine launcher clicks.
* **Outputs**: Operational health score ($0-100\%$), recent analysis records, quick navigation.
* **User Actions**:
  * Click "Start New Analysis" $\to$ smooth scrolls to engines grid or navigates to `/analysis/multimodal`.
  * Click "How It Works" $\to$ opens interactive `HowItWorksModal`.
  * Click any engine card $\to$ navigates to respective workspace.
  * Click "View All" in Recent Analyses $\to$ routes to `/history`.
* **API Interactions**:
  * `GET /api/v1/system/status` $\to$ retrieves engine latencies, health scores, total scans.
  * `GET /api/v1/history` $\to$ retrieves recent scan records.
* **Loading State**: Shimmer skeleton blocks across telemetry tiles and tables.
* **Error State**: System Overview gracefully displays `Offline / Backend Unreachable` (Health: $0\%$) if backend is offline.
* **Empty State**: Recent Analyses displays `"No analyses yet. Run your first forensic scan to see live history."` with clock icon.

---

## 6. Authentication Screens

### 6.1 Screen Definition: Login & Registration (`frontend/src/pages/Login.tsx`)
* **Purpose**: Secure onboarding and session acquisition via standard email/password, 1-Click Instant Demo login, or Google OAuth.
* **Components**:
  * Top Logo & Branding (`Logo.tsx`) with subtitle "Multimodal Content Forensics".
  * Theme Toggle (`ThemeToggle.tsx`) anchored at top-right.
  * Instant Demo Access Button (`Zap` icon, blue-gradient).
  * Google Sign-In Button with official Google 4-color SVG.
  * Form inputs for Email, Password, and Full Name (in registration mode).
  * Password visibility toggle (`Eye` / `EyeOff`).
  * "Remember Me" checkbox with auto-fill demo credentials shortcut.
  * Toggle between "Sign In" and "Create Account" modes.
  * Bottom security tagline with `Shield` icon ("Securing truth in the age of AI.").
* **Inputs**:
  * Email (`type="email"`, required)
  * Password (`type="password"`, minLength: 6, required)
  * Full Name (`type="text"`, required in registration mode)
  * Remember Me checkbox
* **Outputs**: JWT access token stored in `localStorage` (`authq_token`), user profile object (`authq_user`), auto-redirect to `/dashboard`.
* **User Actions**:
  * Click "Instant Demo Access" $\to$ automatically logs in as demo user (`demo@authentiq.ai`) without entering credentials.
  * Click "Continue with Google" $\to$ triggers Firebase popup or Google Identity Services.
  * Fill email/password $\to$ submits form $\to$ acquires token $\to$ navigates to `/dashboard`.
* **API Interactions**:
  * `POST /api/v1/auth/login`
  * `POST /api/v1/auth/register`
  * `POST /api/v1/auth/demo`
  * `POST /api/v1/auth/google`
* **Loading State**: Submit buttons disabled with `"Authenticating..."` label and spinner.
* **Error State**: Red banner alert displaying server error message (e.g., `"Invalid email or password"`, `"User already registered"`).
* **Empty State**: Initial state with clean empty input fields and auto-fill helper link.

---

## 7. Detection Interface Framework

All detection engine workspaces share a consistent two-column layout:
* **Left Column (Workbench)**: Upload dropzone, file preview / audio player / video player / textarea, demo sample carousel, and primary execution action buttons.
* **Right Column (Results Panel)**: Appears upon successful analysis completion, rendering verdict badge, confidence gauge, SHA-256 evidence hash, forensic artifact breakdown cards, summary narrative, and 1-click "Generate Official Certificate" action.

---

## 8. Text Analysis UI

### 8.1 Screen Definition: Text Detection (`frontend/src/pages/TextDetection.tsx`)
* **Purpose**: Forensic stylometric and entropy inspection of textual content to detect AI-authored text.
* **Components**:
  * Header with `FileText` icon, title, and descriptive subtitle.
  * `DemoSampleSelector` (`modality="text"`): Pre-curated sample library with authentic human prose and formulaic AI texts.
  * Textarea input with real-time word count and character count indicators.
  * Action bar with "Reset" and "Analyze Text" buttons.
  * Results Panel with verdict badge, confidence gauge, Shannon Token Entropy score, Sentence Burstiness score, AI discourse marker list, and "Generate Official Certificate" button.
* **Inputs**:
  * Multiline text string ($10$ to $50,000$ characters).
* **Outputs**:
  * `verdict`: `Likely AI-Generated` | `Authentic` | `Uncertain`
  * `confidenceScore`: Integer ($0 - 100\%$)
  * `artifacts`: Shannon Token Entropy ($0-100\%$), Sentence Length Burstiness ($0-100\%$), Detected Discourse Markers ($0-100\%$).
  * `summary`: Human-readable forensic interpretation.
  * `analysisId`: Unique UUID.
* **User Actions**:
  * Paste text or select a demo sample $\to$ click "Analyze Text".
  * Click "Reset" $\to$ clears textarea and results.
  * Click "Generate Official Certificate" $\to$ certifies result and navigates to `/reports`.
* **API Interaction**: `POST /api/v1/detect/text` with `{ text, model: "heuristic" }`.
* **Loading State**: Button displays `Sparkles` pulsing icon with text `"Evaluating Token Entropy..."`.
* **Error State**: Red banner alert if text is empty or backend returns HTTP 422/500.
* **Empty State**: Initial empty textarea with prompt `"Paste or write the text you wish to analyze..."`.

---

## 9. Image Analysis UI

### 9.1 Screen Definition: Image Detection (`frontend/src/pages/ImageDetection.tsx`)
* **Purpose**: Deep spatial feature analysis and sensor noise modeling for deepfake faces, latent diffusion synthesis, and image splicing.
* **Components**:
  * Header with `ImageIcon` and descriptive subtitle.
  * `DemoSampleSelector` (`modality="image"`): Authentic photos and AI-generated image samples.
  * Drag-and-drop dropzone supporting PNG, JPG, JPEG, WEBP, TIFF (up to 100MB).
  * Interactive image preview container displaying selected image, filename, and file size in MB.
  * Action bar with "Reset" and "Analyze Image" buttons.
  * Results Panel with manipulation verdict, confidence gauge, analysis ID, Error Level Analysis (ELA) anomaly score, High-Pass residual score, Noise floor RMS anomaly score, summary narrative, and "Generate Official Certificate" button.
* **Inputs**: Single image file (`File` object via file picker or drag-and-drop).
* **Outputs**: Verdict, confidence percentage, SHA-256 hash, ELA metrics (`mean_error`, `max_error`), high-frequency energy, noise RMS.
* **User Actions**:
  * Drag & drop file or pick via file dialog $\to$ preview renders $\to$ click "Analyze Image".
  * Click "Reset" $\to$ clears preview and results.
  * Click "Generate Official Certificate" $\to$ creates report.
* **API Interaction**: `POST /api/v1/detect/image` (multipart/form-data: `file`).
* **Loading State**: Action button shows pulsing sparkles with text `"Inspecting Sensor Noise..."`.
* **Error State**: Red banner alert if file decoding fails or exceeds 100MB limit.
* **Empty State**: Dropzone with cloud upload icon and prompt `"Drop an image here or browse files"`.

---

## 10. Audio Analysis UI

### 10.1 Screen Definition: Audio Detection (`frontend/src/pages/AudioDetection.tsx`)
* **Purpose**: Acoustic spectral analysis and voice synthesis detection for cloned voices, neural vocoders, and deepfake audio.
* **Components**:
  * Header with `Mic` icon and descriptive subtitle.
  * `DemoSampleSelector` (`modality="audio"`): Speech samples (real human voice vs neural TTS clones).
  * Drag-and-drop dropzone supporting WAV, MP3, FLAC, M4A, OGG (up to 100MB).
  * HTML5 Audio Player for interactive playback verification.
  * Action bar with "Reset" and "Analyze Audio" buttons.
  * Results Panel with synthetic voice verdict, confidence gauge, Librosa acoustic artifacts (Spectral Centroid, Spectral Rolloff, Zero-Crossing Rate, HPSS Harmonic Energy Ratio), summary, and "Generate Official Certificate" button.
* **Inputs**: Audio file (`File` object).
* **Outputs**: Verdict, confidence percentage, SHA-256 hash, 26-feature acoustic artifact values, summary narrative.
* **User Actions**:
  * Select file $\to$ listen to audio player $\to$ click "Analyze Audio".
  * Click "Reset" $\to$ clears player and results.
  * Click "Generate Official Certificate" $\to$ creates report.
* **API Interaction**: `POST /api/v1/detect/audio` (multipart/form-data: `file`).
* **Loading State**: Action button displays `"Extracting Acoustic Features..."`.
* **Error State**: Red alert banner if audio decoding or Librosa extraction fails.
* **Empty State**: Dropzone with audio mic icon and supported audio formats list.

---

## 11. Video Analysis UI

### 11.1 Screen Definition: Video Detection (`frontend/src/pages/VideoDetection.tsx`)
* **Purpose**: 16-frame uniform temporal sampling and frame-to-frame prediction-drift variance analysis for deepfake video detection.
* **Components**:
  * Header with `Video` icon and subtitle.
  * `DemoSampleSelector` (`modality="video"`): Video footage samples.
  * Drag-and-drop dropzone supporting MP4, WEBM, MOV, MKV (up to 100MB).
  * HTML5 Video Player with playback and scrub controls.
  * Action bar with "Reset" and "Analyze Video" buttons.
  * Results Panel with manipulation verdict, confidence gauge, temporal drift percentage ($\sigma_{\text{drift}}$), spatial fake score, summary narrative, and "Generate Official Certificate" button.
* **Inputs**: Video file (`File` object).
* **Outputs**: Overall verdict, confidence percentage, temporal variance ($\sigma_{\text{drift}}$), sampled frame metrics.
* **User Actions**:
  * Upload video $\to$ preview in player $\to$ click "Analyze Video".
  * Click "Reset" $\to$ clears video and results.
  * Click "Generate Official Certificate" $\to$ creates report.
* **API Interaction**: `POST /api/v1/detect/video` (multipart/form-data: `file`).
* **Loading State**: Action button displays `"Sampling Video Frames..."`.
* **Error State**: Red alert banner if OpenCV video stream decoding fails.
* **Empty State**: Dropzone with video icon and supported video formats list.

---

## 12. Multimodal Analysis UI

### 12.1 Screen Definition: Multimodal Analysis (`frontend/src/pages/MultimodalAnalysis.tsx`)
* **Purpose**: Cross-modal fused verification aggregating text, image, audio, and video evidence via Dynamic Decision-Level Fusion.
* **Components**:
  * Header with `Layers` icon and subtitle.
  * `DemoSampleSelector` (`modality="all"`): Multi-asset demo library.
  * 4 Modality Input Slots in a grid:
    1. **Text / Transcript Slot**: Inline caption or transcript text input.
    2. **Image Evidence Slot**: Image file picker with remove (`X`) button.
    3. **Audio Track Slot**: Audio file picker with remove (`X`) button.
    4. **Video Footage Slot**: Video file picker with remove (`X`) button.
  * Active Modality Counter: Displays staged modalities (e.g., `3 / 4 Modalities Selected`).
  * Dynamic Weight Fusion description callout (`GitMerge` icon).
  * Action bar with "Reset All" and "Run Multimodal Analysis" buttons.
  * Results Panel rendering Fused Anomaly Index, overall confidence score, active modality score pills (e.g., `Text: 88%`, `Image: 92%`), forensic incoherence indicators, summary narrative, and "Generate Official Certificate" button.
* **Inputs**: Any combination of text string, image file, audio file, video file (minimum 1 required).
* **Outputs**: Fused verdict, composite confidence score, per-modality breakdown scores, forensic incoherence artifacts.
* **User Actions**:
  * Stage 1 to 4 modalities $\to$ click "Run Multimodal Analysis".
  * Remove any staged modality individually $\to$ counter updates dynamically.
  * Click "Reset All" $\to$ clears all staged media and results.
  * Click "Generate Official Certificate" $\to$ creates report.
* **API Interaction**: `POST /api/v1/detect/multimodal` (multipart/form-data: `text`, `imageFile`, `audioFile`, `videoFile`).
* **Loading State**: Action button displays `"Executing Cross-Modal Fusion..."`.
* **Error State**: Red alert banner if no modalities are staged or network fails.
* **Empty State**: 4 empty modality staging slots with `Plus` icons and prompt to stage assets.

---

## 13. Results Screen Architecture

Results across all single and multimodal detection workspaces follow a standardized design hierarchy:

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ FORENSIC REPORT HEADER                      [ ID: a1b2c3d4-e5f6-... ]       │
├─────────────────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ [🛡️ Check/Alert]  MANIPULATION VERDICT: Likely Manipulated (92%)       │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────────────────┤
│ ACTIVE MODALITY BREAKDOWN (Multimodal only)                                 │
│ [ Text: 88% ]  [ Image: 94% ]  [ Audio: 62% ]  [ Video: 91% ]               │
├─────────────────────────────────────────────────────────────────────────────┤
│ FORENSIC ARTIFACTS & SIGNALS                                                │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Error Level Analysis (ELA)                                  Anomaly: 84%│ │
│ │ JPEG recompression quantization delta: mean error 2.84, max error 84.0  │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Sensor Noise Residual Floor                                 Anomaly: 78%│ │
│ │ High-frequency noise variance is inconsistent with authentic optics.   │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────────────────┤
│ FORENSIC SUMMARY NARRATIVE                                                  │
│ "High confidence synthetic image detection. Significant Error Level Analysis│
│ anomalies and high-frequency noise variance indicate generative synthesis." │
├─────────────────────────────────────────────────────────────────────────────┤
│ [📄 Generate Official Certificate →]                                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 14. Authenticity Score Presentation

* **Score Range**: $0\%$ to $100\%$ confidence score.
* **Threshold Classification**:
  * **Authentic**: Confidence $\ge 75\%$ for authentic class $\to$ Emerald Green badge (`#16A34A`), green border (`#BBF7D0`), `ShieldCheck` icon.
  * **Likely Manipulated / AI-Generated**: Confidence $\ge 75\%$ for manipulated class $\to$ Crimson Red badge (`#DC2626`), crimson border (`#FECACA`), `ShieldAlert` icon.
  * **Uncertain**: Confidence between $50\%$ and $74\%$ $\to$ Amber Orange badge (`#D97706`), amber border (`#FDE68A`), `HelpCircle` icon.

---

## 15. Modality-Level Results Presentation

In multimodal analysis, individual modality scores are rendered as discrete badge pills with direct score percentages:
* `Text: XX%`
* `Image: XX%`
* `Audio: XX%`
* `Video: XX%`

Omitted modalities are not rendered, preventing misleading zero-value assumptions.

---

## 16. Confidence / Probability Presentation

* Every verdict is strictly accompanied by its exact mathematical confidence percentage: `Verdict (Confidence%)` (e.g., `Likely Manipulated (94%)`).
* Gauge indicators use smooth CSS transitions to animate from $0\%$ to target score upon response arrival.

---

## 17. Explainability & Forensic Evidence Presentation

Forensic evidence is structured into discrete `ForensicArtifact` cards containing:
1. **Artifact Name**: (e.g., `Error Level Analysis (ELA)`, `High-Pass Residual Energy`, `Shannon Token Entropy`, `Spectral Centroid Shift`, `Temporal Prediction Drift`).
2. **Anomaly Score Badge**: Color-coded anomaly percentage ($<40\%$ Green, $40-70\%$ Amber, $>70\%$ Red).
3. **Technical Description**: Exact parameter values and empirical explanation explaining *why* the score was assigned.

---

## 18. Loading States & Progressive Feedback

* **Buttons**: Disabled state with opacity `0.6`, spinning `Loader2` or pulsing `Sparkles` icon, and descriptive status text.
* **Dashboard Telemetry**: Shimmer skeleton blocks across cards while fetching `GET /api/v1/system/status`.
* **Demo Sample Download**: Individual sample card shows inline `Loader2` spinner during blob download.
* **PDF Export**: Report modal shows `"Generating PDF Dossier..."` loading state with spinner.

---

## 19. Error States & Network Exception UX

* **Backend Network Offline**: Red alert banner at top of workspace: `"Unable to connect to authentication server. Please ensure the backend is running at http://localhost:8000/api/v1"`.
* **API Error Response**: Form/workspace extracts error detail message (`errData.detail` or `errData.message`) and presents it in a high-contrast red warning box.
* **Session Expiry (401 Unauthorized)**: Auth service automatically clears `authq_token` and `authq_user` from `localStorage` and smoothly redirects unauthenticated analysts to `/login`.

---

## 20. Empty States & First-Time User Experience

* **Recent Analyses**: Empty state displays clock icon with message `"No analyses yet. Run your first forensic scan to see live history."`.
* **History Page**: Empty table displays search icon with message `"No analysis records found matching your filters."`.
* **Reports Page**: Empty state displays document icon with button `"Generate Your First Report"`.
* **Dropzones**: Clear illustration with cloud upload icon, drag instructions, format tags, and "Browse Files" button.

---

## 21. Unsupported File States & Validation Alerts

* **Client-Side Format Guard**: If a user attempts to upload an unsupported file (e.g., `.exe`, `.zip`), the file input filter restricts selection, and dropzone immediately displays an error: `"Unsupported file format. Please upload a valid media file."`.
* **File Size Guard**: If a file exceeds $100\text{ MB}$, client validation immediately halts upload: `"File size exceeds the 100 MB limit."`.

---

## 22. Model-Unavailable & Degraded States

* **Engine Health Degradation**: If an AI model checkpoint is missing or offline, `SystemOverview.tsx` marks the specific engine tile as `degraded` with latency `Offline`.
* **Multimodal Fallback**: The multimodal fusion engine automatically re-normalizes weights across remaining active modalities, ensuring system operation is never halted by an isolated offline engine.

---

## 23. Responsive Design & Breakpoints

```text
┌──────────────────────────────┬──────────────────────────────┬──────────────────────────────┐
│ Breakpoint                   │ Layout Adaptation            │ Sidebar Behavior             │
├──────────────────────────────┼──────────────────────────────┼──────────────────────────────┤
│ Desktop (≥ 1024px)           │ Multi-column side-by-side    │ Persistent 260px left sidebar│
│ Tablet (768px - 1023px)      │ 2-column stacked grid        │ Collapsible slide-over drawer│
│ Mobile (< 768px)             │ Single-column full width     │ Off-canvas drawer (☰ button) │
└──────────────────────────────┴──────────────────────────────┴──────────────────────────────┘
```

### 23.1 Mobile UX Optimizations
* Search bar compresses to icon on small mobile screens.
* Dropzone padding reduces from `48px` to `24px`.
* History table enables smooth horizontal scroll with sticky column headers.

---

## 24. Accessibility & WCAG Compliance

1. **WCAG 2.1 AA Contrast**: All text elements maintain $\ge 4.5:1$ contrast against background in both Light and Dark themes.
2. **Keyboard Focus Rings**: Interactive elements feature a distinct `2px solid var(--blue-primary)` focus ring (`:focus-visible`).
3. **Screen Reader Support**: All icons include `aria-label` tags; modal dialogs implement `aria-modal="true"` and trap focus.
4. **Keyboard Shortcuts**: Global search triggers on `⌘K` / `Ctrl+K`; modals dismiss on `Escape` key.

---

## 25. Typography System

* **Primary Font Family:** `Inter`, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif.
* **Monospace Font (Hashes, IDs, Checksums):** `ui-monospace`, `SFMono-Regular`, `Menlo`, `Monaco`, `Consolas`, monospace.

### 25.1 Type Hierarchy Scale
```text
┌────────────────────────┬─────────────┬─────────────┬──────────────────────────────────────┐
│ Level                  │ Font Size   │ Font Weight │ Usage Context                        │
├────────────────────────┼─────────────┼─────────────┼──────────────────────────────────────┤
│ Display / Hero Title   │ 2.0 - 2.5rem│ 800         │ Hero banner title                    │
│ Page Heading (H1)      │ 1.6rem      │ 800         │ Page titles (Text, Image, History)   │
│ Section Heading (H2)   │ 1.25rem     │ 800         │ Main section headings                │
│ Card Heading (H3)      │ 1.0 - 1.1rem│ 700         │ Card headers, Modal titles           │
│ Body Regular           │ 0.88 - 0.9rem│ 400 / 500   │ Descriptions, summaries, inputs      │
│ Metadata / Captions    │ 0.75 - 0.8rem│ 600 / 700   │ Badges, timestamps, file sizes, tags │
│ Monospace Data         │ 0.75 - 0.8rem│ 500         │ SHA-256 hashes, UUIDs, code snippets │
└────────────────────────┴─────────────┴─────────────┴──────────────────────────────────────┘
```

---

## 26. Color Palette & Theme Tokens

### 26.1 Complete Design Tokens (`frontend/src/index.css`)

```text
┌──────────────────────────────┬──────────────────────────────┬──────────────────────────────┐
│ Token Variable               │ Light Theme Value            │ Dark Theme Value             │
├──────────────────────────────┼──────────────────────────────┼──────────────────────────────┤
│ --bg-app                     │ #F4F8FC (Ice Mist)           │ #070D19 (Deep Obsidian Navy) │
│ --bg-page                    │ #F7FAFD                      │ #0B1426 (Midnight Slate)     │
│ --bg-card                    │ #FFFFFF (Pure White)         │ #0F1D38 (Dark Navy Surface)  │
│ --bg-card-subtle             │ #F0F6FD                      │ #132446                      │
│ --bg-card-hover              │ #F8FAFD                      │ #16294F                      │
│ --bg-sidebar                 │ #FFFFFF                      │ #0B1426                      │
│ --bg-header                  │ rgba(255, 255, 255, 0.88)    │ rgba(11, 20, 38, 0.90)       │
│ --bg-input                   │ #FFFFFF                      │ #0F1D38                      │
│ --bg-input-subtle            │ #FAFBFD                      │ #132446                      │
│ --bg-pill                    │ #F1F5F9                      │ #1B2E56                      │
│ --blue-primary               │ #1D70F5 (Cobalt Blue)        │ #3B82F6 (Electric Blue)      │
│ --blue-primary-hover         │ #1558C9                      │ #60A5FA                      │
│ --blue-soft-light            │ #EFF6FF                      │ rgba(59, 130, 246, 0.15)     │
│ --blue-soft-border           │ #DBEAFE                      │ rgba(59, 130, 246, 0.3)      │
│ --text-navy-main             │ #0B1B3D (Deep Navy)          │ #F1F5F9 (Crisp Off-White)    │
│ --text-navy-heading          │ #07132B                      │ #FFFFFF                      │
│ --text-navy-body             │ #334155 (Slate Body)         │ #CBD5E1 (Light Slate)        │
│ --text-navy-muted            │ #64748B (Cool Gray)          │ #94A3B8                      │
│ --border-light               │ #E2EDF8                      │ #1E3A8A                      │
│ --border-card                │ #E1ECF7                      │ #1E293B                      │
│ --status-authentic-bg        │ #F0FDF4                      │ rgba(22, 163, 74, 0.15)      │
│ --status-authentic-text      │ #16A34A                      │ #86EFAC                      │
│ --status-ai-bg               │ #FEF2F2                      │ rgba(220, 38, 38, 0.15)      │
│ --status-ai-text             │ #DC2626                      │ #FCA5A5                      │
│ --status-uncertain-bg        │ #FFFBEB                      │ rgba(217, 119, 6, 0.15)      │
│ --status-uncertain-text      │ #D97706                      │ #FDE047                      │
└──────────────────────────────┴──────────────────────────────┴──────────────────────────────┘
```

---

## 27. Spacing, Grid & Elevation Tokens

* **Base Grid Unit:** $4\text{px}$ ($4, 8, 12, 16, 20, 24, 32, 40, 48\text{px}$).
* **Border Radii:**
  * Pill / Tags: `6px` / `8px`
  * Buttons / Inputs: `10px` / `12px`
  * Standard Cards: `14px` / `16px`
  * Hero / Large Modals: `20px` / `24px`
* **Box Shadows:**
  * Subtle Card: `0 2px 8px rgba(11, 27, 61, 0.04)`
  * Interactive Card Hover: `0 4px 16px rgba(11, 27, 61, 0.06)`
  * Modal Floating: `0 12px 32px rgba(11, 27, 61, 0.12)`
  * Primary Button Blue Glow: `0 4px 14px rgba(29, 112, 245, 0.35)`

---

## 28. Component Hierarchy & Inventory

```text
frontend/src/components/
├── Logo.tsx ──────────────── Brand shield icon + title + subtitle
├── ThemeToggle.tsx ───────── Light / Dark mode switcher button
├── ProtectedRoute.tsx ────── Auth guard redirecting to /login
├── DashboardLayout.tsx ───── Main flex shell (Sidebar + Header + Outlet)
├── Sidebar.tsx ───────────── Navigation menu with active links
├── Header.tsx ────────────── Search, notifications, theme toggle, profile menu
├── Hero.tsx ──────────────── Welcome banner + detection scores preview
├── AnalysisCard.tsx ──────── 5 engine launcher cards
├── SystemOverview.tsx ────── Circular health gauge + engine statuses
├── RecentAnalyses.tsx ────── Dashboard recent scans table
├── QuickActions.tsx ──────── 4 shortcut action cards
├── PrivacyBanner.tsx ─────── Zero-retention compliance callout
├── DemoSampleSelector.tsx ── Pre-curated sample carousel per modality
└── HowItWorksModal.tsx ───── Interactive 4-step modal with architecture guide
```

---

## 29. Forms & Input Design

* **Text Inputs (`authq-input`)**: `10px` rounded border, `1px solid var(--border-light)`, clear focus glow ring (`0 0 0 3px var(--blue-accent-glow)`).
* **Password Fields**: Include right-aligned visibility toggle button (`Eye` / `EyeOff`) with `aria-label`.
* **Sliders (Sensitivity Settings)**: Native HTML5 range input styled with cobalt blue active track and thumb hover elevation.
* **Toggles (Zero Retention)**: Clean switch toggle with green active confirmation badge.

---

## 30. Validation

1. **Email Format**: Standard regex pattern verification on form submission.
2. **Password Length**: Minimum 6 characters required.
3. **File Types**: Validated on file drop and selection via file extension and MIME type.
4. **File Size**: Client-side rejection if `file.size > 100 * 1024 * 1024` bytes.
5. **Text Length**: Validated to ensure non-empty whitespace and length between $10$ and $50,000$ characters.

---

## 31. User Feedback & Toast Systems

* **Toast Alerts (`Reports.tsx`)**: Fixed floating toast at bottom-right (`#10B981` success, `#EF4444` error) with automatic dismissal after 4 seconds.
* **Inline Error Banners**: Prominent high-contrast red callout boxes rendered directly inside the active card.
* **Copy Feedback**: "Copy API Key" button updates to `"Copied!"` with `CheckCircle` icon for 2 seconds.

---

## 32. Security, Privacy & Zero-Retention UX

1. **Zero-Retention Guarantee**: Highlighted across `PrivacyBanner.tsx`, `Settings.tsx`, and `About.tsx`.
2. **Cryptographic Non-Repudiation**: Every analysis produces a verifiable SHA-256 checksum prominently featured on result cards and forensic reports.
3. **Secure Token Storage**: JWT Bearer tokens stored in browser `localStorage` and automatically attached via HTTP `Authorization: Bearer <token>` headers.
4. **Sanitized PDF Generation**: PDF exports strip all active script tags and render strictly sanitized SVG/vector paths.

---

## 33. Print & PDF Export Behavior

### 33.1 Print Stylesheet (`@media print`)
* Automatically suppresses Sidebar, Header, buttons, and navigation elements.
* Enforces high-contrast white background and black/slate typography.
* Expands report container to $100\%$ printable page width with clean page breaks.

### 33.2 Client-Side PDF Generation (`frontend/src/utils/pdfGenerator.ts`)
* **Primary Renderer**: Utilizes `html2canvas` and `jspdf` to capture the rendered dossier element at $2\times$ resolution.
* **Vector Fallback**: Direct vector drawing pipeline producing crisp A4 forensic certificates with dark navy header (`#0A2540`), cyan accent line (`#00D4B2`), verdict badge box, evidence specification table, and SHA-256 provenance footer.
* **File Naming Convention**: `AUTHENTIQ-AI-Forensic-Report-{ReportNumber}.pdf`.

---

## 34. Acceptance Criteria

```text
┌────┬────────────────────────────────────┬─────────────────────────────────────────────────────────────┐
│ ID │ Screen / Feature                   │ Acceptance Criteria                                         │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC1│ Authentication & Session Guard     │ Unauthenticated users navigating to protected routes are    │
│    │                                    │ redirected to /login. Successful login stores JWT token.    │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC2│ 1-Click Instant Demo Login         │ Clicking "Instant Demo Access" logs in without credentials   │
│    │                                    │ and immediately routes to /dashboard.                       │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC3│ Theme Switching                    │ Clicking ThemeToggle toggles data-theme attribute on <html>  │
│    │                                    │ and persists state across page reloads in localStorage.     │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC4│ Single-Modality Detection (T/I/A/V)│ Uploading media or text executes POST /detect/{modality} and│
│    │                                    │ renders verdict, confidence score, and forensic artifacts.  │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC5│ Multimodal Dynamic Fusion          │ Staging 1 to 4 modalities submits multipart payload and      │
│    │                                    │ renders fused index with individual modality score pills.   │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC6│ Demo Sample Library Loading        │ Clicking any demo sample downloads file/text and populates   │
│    │                                    │ workbench preview ready for immediate analysis.             │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC7│ 1-Click Report Certification       │ Clicking "Generate Official Certificate" calls POST /reports│
│    │                                    │ and navigates analyst to /reports with certified record.    │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC8│ PDF Export & Print Generation      │ Clicking "Export PDF" downloads multi-page PDF dossier with │
│    │                                    │ genuine SHA-256 checksum and forensic artifact scores.      │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ AC9│ Historical Audit Search & CSV      │ Typing in history search bar filters records in real-time;   │
│    │                                    │ clicking "Export CSV" downloads valid audit log file.       │
├────┼────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│AC10│ System Health & Degraded Fallback  │ When backend is unreachable, UI displays health score 0%    │
│    │                                    │ with "Offline" badges without crashing or throwing errors.  │
└────┴────────────────────────────────────┴─────────────────────────────────────────────────────────────┘
```
