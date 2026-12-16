# Technology Stack

This document details the languages, frameworks, AI models, libraries, and architectural choices powering the **AI Marketing Content Assistant**.

---

## Core Stack Overview

| Layer | Technology | Version / Model | Role |
| :--- | :--- | :--- | :--- |
| **Frontend** | React | `18.2.0` | Single-page application for campaign generation, A/B experiments, and human evaluation |
| **UI Icons & Styling** | Lucide React, CSS3 | `^0.468.0` | Modern iconography, responsive grid layouts, and interactive animations |
| **Backend API** | FastAPI + Uvicorn | `0.115.6` / `0.34.0` | Async REST API, OpenAPI docs (`/docs`), static asset hosting (`/generated`) |
| **Validation & Config** | Pydantic / Pydantic Settings | `2.10.4` / `2.7.0` | Strict request/response schemas and `.env` configuration management |
| **Cloud LLM** | Google Gemini API (`google-genai`) | `gemini-2.5-flash` | Structured JSON marketing copy, art direction, storyboards, and 7-metric AI evaluation |
| **Local Image AI** | Black Forest Labs FLUX.2 (`diffusers`) | `FLUX.2-klein-4B` | Local text-free commercial background photography generation |
| **Local Video AI** | Lightricks LTX-Video (`diffusers`) | `LTX-Video` | Local multi-scene marketing video synthesis stitched into MP4 |
| **Deep Learning Runtime** | PyTorch (CUDA), Transformers, Hugging Face Hub | `torch` (CUDA), `diffusers 0.38.0`, `transformers 5.9.0` | Local bfloat16 inference with CPU offloading and VAE tiling/slicing |
| **Creative Compositing** | Pillow (PIL) | `11.1.0` | Variance-based quadrant placement, luminance contrast, scrims, and typography overlays |
| **Local Persistence** | SQLAlchemy + SQLite | SQLite 3 | Zero-config local persistence for campaigns and human evaluation ratings |
| **Cloud Database (Planned)** | Supabase (PostgreSQL) | PostgreSQL (`jsonb`) | Production-ready relational schema (`docs/supabase-schema.sql`) |

---

## Detailed Breakdown by Layer

### 1. Frontend (`frontend/`)
- **React 18 (`react`, `react-dom`, `react-scripts`)**: Component-driven UI organized around clear research workflows:
  - `AuthPage.js` — Interactive onboarding/login gate with cursor-tracking mascot animation.
  - `GeneratorForm.js` — Product brief form with Strategy, Goal, Tone, Platform, Language, and Video Duration/FPS controls.
  - `ExperimentDashboard.js` — Side-by-side comparison of AIDA, PAS, and Benefit-Focused variants with winner badge and metric breakdown.
  - `ResultDashboard.js` — Full campaign viewer with one-click copy, creative image/video downloads, 7-dimension `ScoreMeter` panel, research notes, and improvement tips.
  - `FeedbackPanel.js` — Human evaluation form (1–5 rating + qualitative notes) for thesis correlation analysis.
  - `SavedCampaigns.js` — Quick access to locally stored campaigns.
- **Native Fetch API (`services/api.js`)**: Lightweight REST wrapper with configurable `REACT_APP_API_BASE_URL`.

### 2. Backend (`backend/`)
- **FastAPI (`app/main.py`)**: High-performance async Python web framework with automatic Swagger/OpenAPI documentation, global exception middleware, CORS support, and static asset serving at `/generated`.
- **Pydantic v2 (`app/models.py`)**: Enforces strict field validation on inputs (e.g., `video_duration` 2–60s, `video_fps` 8–24 FPS, rating 1–5) and guarantees consistent JSON contracts for `CampaignOutput` and `CampaignExperimentOutput`.
- **Deterministic Prompt Engine (`app/prompts.py`)**: Maps user selections across 5 **Prompt Strategies**, 5 **Campaign Goals**, 5 **Brand Tones**, and 5 **Platforms** into explicit copywriting, visual mood, lighting, typography, and composition guardrails.

### 3. Hybrid AI & Multimodal Generation (`app/ai_service.py`, `app/local_ai.py`, `app/creative_renderer.py`)
- **Google Gemini (`google-genai`)**: Invoked asynchronously via `client.aio.models.generate_content()` with `response_mime_type="application/json"` to guarantee parseable, structured campaign packages.
- **FLUX.2-klein-4B (`black-forest-labs/FLUX.2-klein-4B`)**: Runs locally in `bfloat16` with sequential CPU offloading and VAE tiling/slicing to fit within consumer GPU VRAM budgets while generating 768×768 and 768×960 commercial backgrounds.
- **LTX-Video (`Lightricks/LTX-Video`)**: Generates sequential 512×768 scene clips from Gemini-authored `video_generation_prompts`, enforcing physics-friendly negative prompts and automatic OOM recovery, then stitches scenes into MP4 via `diffusers.utils.export_to_video`.
- **Pillow Compositor (`app/creative_renderer.py`)**: Performs grayscale variance analysis across image quadrants to locate unobstructed negative space, calculates region luminance for automatic light/dark text contrast, renders a soft gradient scrim, and overlays brand name, wrapped headline, body copy, and a pill-shaped CTA button.

### 4. Persistence & Schema (`app/storage.py`, `docs/supabase-schema.sql`)
- **SQLite + SQLAlchemy**: Stores generated campaigns and human feedback locally in `backend/data/thesis_database.db` with JSON-serialized payloads for effortless schema evolution.
- **Supabase PostgreSQL Starter Schema**: Pre-designed SQL migration (`campaigns`, `prompt_experiments`, `feedback` tables with `jsonb` columns and indexes) ready for cloud deployment.

---

## Key Engineering Trade-offs

1. **Hybrid Cloud LLM + Local Media Generation**: Using Gemini 2.5 Flash for structured copy and art direction keeps text latency low and reasoning quality high, while running FLUX.2 and LTX-Video locally eliminates per-image/per-video API costs during thesis experimentation.
2. **Programmatic Typography over End-to-End Diffusion Text**: Decoupling clean photographic background generation from deterministic Pillow text rendering prevents garbled AI text and ensures brand-accurate headlines, offers, and CTAs.
3. **Graceful Offline/Mock Fallbacks**: Both the LLM layer and the GPU diffusion layer degrade cleanly to deterministic local fallbacks, allowing the full UI and research workflow to be demonstrated on machines without API keys or a CUDA GPU.
