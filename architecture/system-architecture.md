# System Architecture

This document outlines the technical architecture of the **AI Marketing Content Assistant**, a full-stack multimodal marketing generation and prompt-engineering research platform.

---

## 1. High-Level System Architecture

The system follows a decoupled client–server architecture with a hybrid AI inference layer that combines cloud LLM reasoning (**Google Gemini 2.5 Flash**) with local GPU-accelerated generative media (**FLUX.2-klein-4B** and **LTX-Video**) and deterministic typographic compositing (**Pillow**).

```mermaid
flowchart TB
    subgraph Client["Frontend (React 18 SPA)"]
        UI_Auth["AuthPage (Interactive Mascot Entry)"]
        UI_Form["GeneratorForm (Brief, Strategy, Goal, Tone, Video Controls)"]
        UI_Exp["ExperimentDashboard (A/B Variant Comparison)"]
        UI_Res["ResultDashboard (Copy, Creatives, Video, AI Scores)"]
        UI_FB["FeedbackPanel (1-5 Human Evaluation)"]
        UI_Saved["SavedCampaigns (Local History)"]
        API_Client["services/api.js (Fetch REST Client)"]
    end

    subgraph Backend["Backend (FastAPI + Uvicorn)"]
        Router["main.py (REST Endpoints & Static /generated Mount)"]
        Models["models.py (Pydantic v2 Schemas & Validation)"]
        Prompts["prompts.py (Goal / Tone / Platform / Strategy Matrix)"]
        AIService["ai_service.py (Orchestrator, Normalization & A/B Runner)"]
        Renderer["creative_renderer.py (Quadrant Analysis, Luminance Contrast & Scrim)"]
        LocalAI["local_ai.py (Diffusers Pipeline Manager)"]
        Storage["storage.py (SQLAlchemy ORM)"]
    end

    subgraph Inference["Hybrid AI Inference Layer"]
        Gemini["Google Gemini 2.5 Flash API\n(Structured JSON Copy & Art Direction)"]
        FLUX["FLUX.2-klein-4B (Local CUDA)\n(Background Product Photography)"]
        LTX["LTX-Video (Local CUDA)\n(Multi-Scene Video Synthesis)"]
        Fallback["Deterministic Fallbacks\n(Mock Copy & Procedural Gradients)"]
    end

    subgraph Persistence["Data & Asset Storage"]
        SQLite[("SQLite DB\n(thesis_database.db)")]
        Assets["Local Filesystem\n(generated_assets/*.png, *.mp4)"]
        Supabase[("Supabase PostgreSQL\n(Migration-Ready Schema)")]
    end

    Client --> API_Client
    API_Client -->|HTTP / JSON| Router
    Router --> Models
    Router --> AIService
    Router --> Storage

    AIService --> Prompts
    AIService --> Gemini
    AIService -.->|API Key Missing / Error| Fallback
    AIService --> Renderer

    Renderer --> LocalAI
    Renderer -.->|No GPU / Diffusers Error| Fallback
    LocalAI --> FLUX
    LocalAI --> LTX

    Renderer -->|Save PNG / MP4| Assets
    Router -->|Static Files /generated| Assets
    Storage --> SQLite
    SQLite -.->|docs/supabase-schema.sql| Supabase
```

---

## 2. Campaign & Multimodal Asset Generation Flow

When a user submits a product brief, the backend executes a deterministic prompt-assembly phase, calls Gemini for structured JSON marketing copy and art direction, and offloads CPU/GPU-heavy image and video rendering to worker threads via `asyncio.to_thread` so the FastAPI event loop remains responsive.

```mermaid
sequenceDiagram
    actor User
    participant React as React Frontend
    participant API as FastAPI (/api/generate-campaign)
    participant Prompt as Prompt Engine (prompts.py)
    participant Gemini as Gemini 2.5 Flash
    participant Render as Creative Renderer
    participant GPU as Local GPU (FLUX.2 + LTX-Video)
    participant Disk as generated_assets/

    User->>React: Submit Product Brief + Goal + Tone + Strategy
    React->>API: POST /api/generate-campaign (CampaignInput)
    API->>Prompt: build_campaign_prompt(input, strategy)
    Prompt-->>API: Structured Prompt with Goal/Tone/Platform Guardrails
    API->>Gemini: generate_content(response_mime_type="application/json")
    Gemini-->>API: Structured JSON (Copy, Palette, Typography, Video Prompts, Scores)
    API->>API: _normalize_campaign() & Pydantic Validation

    API->>Render: asyncio.to_thread(create_creative_assets)
    Render->>GPU: FLUX.2-klein-4B (768x768 Square & 768x960 Portrait)
    GPU-->>Render: Clean Product/Lifestyle Backgrounds (No Text)
    Render->>Render: Variance Quadrant Detection + Luminance Contrast + Soft Scrim
    Render->>Render: Render Brand, Headline, Body & Pill CTA (Pillow)
    Render->>Disk: Save {id}_square.png & {id}_portrait.png

    loop For each scene in video_generation_prompts
        Render->>GPU: LTX-Video (512x768, 8n+1 frame budget, OOM fallback)
        GPU-->>Render: Scene Frame Sequence
    end
    Render->>Disk: Stitch & Export {id}_video.mp4
    Render-->>API: CreativeAssets URLs (/generated/...)
    API-->>React: 200 OK (CampaignOutput JSON)
    React-->>User: Display Copy, Scores, Ad Previews & HTML5 Video Player
```

---

## 3. A/B Prompt Strategy Experiment Pipeline

To support controlled academic evaluation, `POST /api/generate-experiment` holds the product brief, **Campaign Goal**, and **Brand Tone** constant while varying only the persuasion framework across three concurrent generation tasks:

| Variant | Persuasion Framework | Focus |
| :--- | :--- | :--- |
| **Variant A** | **AIDA** | Attention (hook) → Interest (detail) → Desire (benefit) → Action (CTA) |
| **Variant B** | **PAS** | Problem (pain point) → Agitation (urgency) → Solution (product) |
| **Variant C** | **Benefit-Focused** | Translates technical features into direct emotional & practical customer value |

1. `run_prompt_experiment()` dispatches all three variants concurrently using `asyncio.gather()`.
2. Each variant receives a 7-dimension AI evaluation (`relevance`, `creativity`, `clarity`, `brand_fit`, `conversion_potential`, `ethical_safety`, and `overall`).
3. The orchestrator selects the highest-scoring `winner_id`, computes the score spread across strategies, and returns a `CampaignExperimentOutput` with a methodology note for thesis reproducibility.
4. Testers can inspect every variant side-by-side and submit a 1–5 human rating (`POST /api/feedback`) to compare **AI quality scores vs. human evaluation scores**.

---

## 4. Creative Compositing & Readability Engine

Raw diffusion models often produce illegible text when asked to render typography directly. This system solves that problem with a two-stage pipeline:

1. **Text-Free Background Synthesis**: `local_ai.py` instructs FLUX.2-klein-4B to generate a clean commercial photograph with natural negative space (`no readable text, no written words, no typography, no watermark`).
2. **Mathematical Layout & Contrast Compositing (`creative_renderer.py`)**:
   - **Negative-Space Quadrant Detection**: Splits the image into four candidate quadrants (capping top/bottom regions to protect the central product subject) and selects the quadrant with the **lowest grayscale pixel variance** (cleanest area for text).
   - **Luminance-Aware Contrast Override**: Computes the mean luminance of the selected quadrant (`> 140` = bright background → dark `#0f172a` text + light scrim; `≤ 140` = dark background → `#ffffff` text + dark scrim) to guarantee readability regardless of model output.
   - **Typography & CTA Pill**: Dynamically selects modern sans-serif (Roboto/Arial) or luxury serif (Lora/Georgia) typography, wraps headlines/body text within safe margins, and draws a rounded accent CTA button.

---

## 5. VRAM Management & Graceful Degradation

Running modern diffusion models locally on consumer GPUs requires strict memory discipline:

- **FLUX.2-klein-4B**: Loaded in `torch.bfloat16` with `enable_sequential_cpu_offload()`, `vae.enable_tiling()`, and `vae.enable_slicing()`, using 4 inference steps (`guidance_scale=1.0`) and explicit `torch.cuda.empty_cache()` + `gc.collect()` before and after each call.
- **LTX-Video**: Loaded in `torch.bfloat16` with `enable_model_cpu_offload()`, VAE slicing/tiling, and an `8n + 1` frame count constraint. If `torch.cuda.OutOfMemoryError` occurs mid-scene, it clears VRAM and automatically retries with a compressed 33-frame / 35-step budget.
- **Zero-Failure Fallbacks**:
  - Missing or invalid `GEMINI_API_KEY` → falls back to deterministic mock campaign generation (`generated_by: "mock-local"`).
  - Missing CUDA/PyTorch/Diffusers → falls back to procedural Pillow gradient + product mockup rendering.

---

## 6. Data Persistence & Cloud Migration Path

- **Local Development (`backend/app/storage.py`)**: Uses SQLAlchemy ORM backed by SQLite (`backend/data/thesis_database.db`) with `campaigns` and `feedback` tables storing structured JSON payloads for rapid iteration.
- **Production / Cloud (`docs/supabase-schema.sql`)**: Provides a ready-to-deploy PostgreSQL schema for Supabase with `uuid` primary keys, `jsonb` columns for `input_data` / `output_data` / `variants`, a dedicated `prompt_experiments` table, foreign-key constraints, rating check constraints (`1..5`), and indexes on `created_at`, `brand_name`, `prompt_strategy`, and `campaign_id`.
