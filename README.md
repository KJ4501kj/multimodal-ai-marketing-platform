# AI Marketing Content Assistant

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Diffusers](https://img.shields.io/badge/Diffusers-FLUX.2_%2B_LTX--Video-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/docs/diffusers)
[![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57?logo=sqlite&logoColor=white)](https://www.sqlalchemy.org/)

A full-stack **multimodal AI marketing generation and prompt-engineering research platform** developed as a Bachelor Thesis prototype for **AI-Based Generation of Marketing and Sales Content**.

The platform transforms a single product brief into a complete, channel-ready marketing package—ad copy, social posts, sales emails, content calendars, storyboards, **local AI-generated advertising graphics**, **multi-scene AI marketing videos**, **controlled A/B prompt strategy experiments**, and **AI-vs-Human quality evaluation**.

> **Explore the Showcase:**
> [System Architecture](./architecture/system-architecture.md) · [Tech Stack](./tech-stack.md) · [Demo & Sample Payloads](./demo/) · [Screenshots & Visuals](./screenshots/) · [Sample Code Highlights](./sample-code/)

---

## Visual Showcase

The backend decouples clean commercial photography generation (**FLUX.2-klein-4B**) from deterministic typographic compositing (**Pillow**), using grayscale variance analysis to locate unobstructed negative space and luminance math to enforce readable contrast automatically.

| Square Social Ad (`768×768` · Local FLUX.2 + Compositor) | Portrait Social Post (`768×960` · Procedural Fallback) |
| :---: | :---: |
| ![Square Ad FLUX Preview](./screenshots/square-ad-flux-preview.png) | ![Portrait Ad Fallback Preview](./screenshots/portrait-ad-fallback-preview.png) |

> A sample multi-scene MP4 video generated locally via **Lightricks LTX-Video** is also available in [`demo/sample-generated-video.mp4`](./demo/sample-generated-video.mp4).

---

## Key Features

### 1. Deterministic Goal, Tone & Strategy Prompt Engine
- Supports **5 persuasion frameworks** (`Balanced`, `AIDA`, `PAS`, `Benefit-Focused`, `Trust-Focused`), **5 campaign goals**, **5 brand tones**, and **5 platforms** (`Instagram`, `LinkedIn`, `TikTok`, `Facebook`, `Email Campaign`) across `English`, `German`, and `Simple English`.
- Translates Goal and Tone selections into explicit copywriting angles, lighting cues, color palettes, typography styles, and CTA directions.

### 2. Controlled A/B Prompt Strategy Experiments
- Generates **3 complete campaign variants concurrently** (`AIDA`, `PAS`, and `Benefit-Focused`) from the same brief while holding Goal and Tone fixed for fair comparison.
- Automatically scores each variant, computes the score spread, highlights the winning strategy, and lets users preview every variant side-by-side.

### 3. Hybrid Cloud + Local Multimodal Asset Pipeline
- **Structured Copy & Art Direction**: Powered by **Google Gemini 2.5 Flash** (`response_mime_type="application/json"`) generating ad headlines, social captions, sales emails, hashtags, content calendars, and video storyboards.
- **Local Image Synthesis (`FLUX.2-klein-4B`)**: Generates text-free commercial photography in `bfloat16` with sequential CPU offloading and VAE tiling/slicing to fit consumer GPUs.
- **Luminance-Aware Ad Compositing (`Pillow`)**: Automatically selects the lowest-variance image quadrant (protecting the hero product), overrides text/scrim colors from region luminance, and renders wrapped brand, headline, body, and pill CTA overlays in Square (`768×768`) and Portrait (`768×960`) formats.
- **Multi-Scene Video Synthesis (`LTX-Video`)**: Generates configurable `2–60s` (`8–24 FPS`) marketing video clips from Gemini-authored scene prompts, with automatic `torch.cuda.OutOfMemoryError` downscaling and MP4 stitching.
- **Zero-Failure Fallbacks**: Automatically degrades to deterministic mock copy and procedural Pillow creatives when running without a Gemini API key or CUDA GPU.

### 4. 7-Dimension AI Scoring & Human-in-the-Loop Evaluation
- Evaluates every campaign across **Relevance**, **Creativity**, **Clarity**, **Brand Fit**, **Conversion Potential**, **Ethical Safety**, and **Overall Score** (`0–100`), alongside structured academic **Research Notes**.
- Captures **1–5 human evaluator ratings** and qualitative comments in SQLite (`thesis_database.db`) to enable empirical comparison of **AI quality scores vs. human evaluation scores**.

---

## Repository Structure

```text
ai-marketing-thesis-project/
├── README.md                          # Project overview, showcase & setup guide
├── tech-stack.md                      # Detailed stack, models & engineering trade-offs
├── architecture/
│   └── system-architecture.md         # Mermaid diagrams, data flows & VRAM strategy
├── demo/
│   ├── README.md                      # Interactive walkthrough & curl examples
│   ├── sample-request.json            # Sample POST /api/generate-campaign payload
│   ├── sample-response.json           # Representative CampaignOutput JSON
│   └── sample-generated-video.mp4     # Sample LTX-Video generated marketing clip
├── screenshots/
│   ├── README.md                      # Visual output gallery & UI capture guide
│   ├── square-ad-flux-preview.png     # FLUX.2 + Pillow composited square ad
│   └── portrait-ad-fallback-preview.png # Procedural fallback portrait ad
├── sample-code/
│   ├── README.md                      # Curated code highlight index
│   ├── goal_tone_prompt_engine.py     # Deterministic Goal/Tone/Strategy prompt matrix
│   ├── luminance_aware_compositor.py  # Quadrant variance & luminance contrast engine
│   ├── vram_safe_local_diffusion.py   # FLUX.2 & LTX-Video VRAM offload + OOM recovery
│   └── ab_experiment_orchestrator.py  # Concurrent asyncio A/B experiment runner
├── backend/
│   ├── app/                           # FastAPI app, AI services, renderer, SQLAlchemy
│   ├── data/                          # Local SQLite database (thesis_database.db)
│   ├── generated_assets/              # Rendered PNG & MP4 creative outputs
│   └── requirements.txt               # Backend & local diffusion dependencies
├── frontend/
│   ├── public/                        # Static HTML & manifest
│   ├── src/                           # React 18 SPA, components & REST client
│   └── package.json                   # Frontend dependencies & scripts
└── docs/
    └── supabase-schema.sql            # Production PostgreSQL schema for Supabase
```

---

## Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** and **npm**
- **Google Gemini API key** from [Google AI Studio](https://aistudio.google.com/) *(optional — runs in mock mode without a key)*
- *(Optional)* **NVIDIA CUDA GPU** + PyTorch CUDA build for local `FLUX.2-klein-4B` and `LTX-Video` generation

### 1. Start the Backend (FastAPI)

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

Install dependencies and configure environment variables:

```bash
pip install -r requirements.txt
# Optional CUDA PyTorch build for local FLUX.2 & LTX-Video:
# pip install torch --index-url https://download.pytorch.org/whl/cu132
```

Create `backend/.env` with your configuration:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
APP_ENV=local
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

Run the API server:

```bash
uvicorn app.main:app --reload --port 8000
```

- **API Base URL:** `http://localhost:8000`
- **Interactive Swagger Docs:** `http://localhost:8000/docs`

### 2. Start the Frontend (React)

Open a second terminal:

```bash
cd frontend
npm install
npm start
```

- **Web App URL:** `http://localhost:3000`

---

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Returns service status, environment, active Gemini model, and UTC timestamp |
| `POST` | `/api/generate-campaign` | Generates a single marketing campaign package + visual/video creatives |
| `POST` | `/api/generate-experiment` | Runs a concurrent A/B experiment across `AIDA`, `PAS`, and `Benefit-Focused` |
| `POST` | `/api/save-campaign` | Persists a selected campaign package to local SQLite storage |
| `GET` | `/api/campaigns` | Lists up to 50 most recently saved campaigns |
| `POST` | `/api/feedback` | Saves a human evaluation rating (`1–5`) and qualitative comment |
| `GET` | `/generated/{filename}` | Serves generated square PNG, portrait PNG, and MP4 video assets |

See [`demo/README.md`](./demo/README.md) for runnable `curl` commands and full JSON payloads.

---

## Academic & Thesis Context

This prototype was engineered to support empirical research on the question:

> *"How do different prompt engineering strategies influence the quality, persuasiveness, and visual readiness of AI-generated marketing and sales content?"*

It enables reproducible experiments by:
1. Fixing product context, Goal, and Tone while varying persuasion frameworks (`AIDA`, `PAS`, `Benefit-Focused`).
2. Recording both **automated 7-dimension AI scores** and **human 1–5 ratings** in a relational database.
3. Providing a clean migration path from local SQLite to **Supabase PostgreSQL** via [`docs/supabase-schema.sql`](./docs/supabase-schema.sql).

---

## Security & API Usage Notes

- **Secret Management:** Never commit `.env` files or expose `GEMINI_API_KEY` in the React frontend. All AI calls are proxied strictly through the FastAPI backend.
- **API Cost Awareness:** Single campaign generation invokes Gemini once; an A/B prompt experiment invokes Gemini three times concurrently. Local `FLUX.2` and `LTX-Video` inference runs on-device with zero per-asset API cost.
