# Demo Walkthrough & Sample Payloads

This folder contains runnable API examples, sample request/response JSON payloads, and a sample AI-generated marketing video produced by the local **LTX-Video** pipeline.

---

## Included Demo Files

| File | Description |
| :--- | :--- |
| [`sample-request.json`](./sample-request.json) | Example `POST /api/generate-campaign` payload for the **LuminaCo Glow Bottle** brief |
| [`sample-response.json`](./sample-response.json) | Representative structured `CampaignOutput` JSON returned by the FastAPI backend |
| [`sample-generated-video.mp4`](./sample-generated-video.mp4) | Sample multi-scene MP4 video clip generated locally via Lightricks `LTX-Video` |

---

## End-to-End Demo Scenarios

### Scenario 1: Single Campaign Generation (`POST /api/generate-campaign`)

Test the backend directly via `curl` once `uvicorn app.main:app --reload --port 8000` is running:

```bash
curl -X POST "http://localhost:8000/api/generate-campaign" \
  -H "Content-Type: application/json" \
  -d @demo/sample-request.json
```

**What happens under the hood:**
1. `prompts.py` injects deterministic **Goal**, **Tone**, **Platform**, and **Strategy** guardrails.
2. `ai_service.py` calls **Gemini 2.5 Flash** (`response_mime_type="application/json"`) to generate ad copy, social captions, sales email, storyboard, color palette, typography direction, and 7 evaluation scores (or falls back gracefully to deterministic mock mode if no API key is configured).
3. `creative_renderer.py` renders square (`768×768`) and portrait (`768×960`) creatives via **FLUX.2-klein-4B** + Pillow compositing, and synthesizes an MP4 video via **LTX-Video** if CUDA dependencies are available.

---

### Scenario 2: Controlled A/B Prompt Strategy Experiment (`POST /api/generate-experiment`)

Run a controlled comparison across **AIDA**, **PAS**, and **Benefit-Focused** strategies while holding Goal and Tone constant:

```bash
curl -X POST "http://localhost:8000/api/generate-experiment" \
  -H "Content-Type: application/json" \
  -d @demo/sample-request.json
```

The API executes all three variants concurrently via `asyncio.gather()`, ranks them by overall AI score, identifies `winner_strategy`, and returns all three complete campaign packages for side-by-side inspection in `ExperimentDashboard`.

---

### Scenario 3: Human-in-the-Loop Thesis Feedback (`POST /api/feedback`)

Record a human evaluator's 1–5 rating and qualitative note in SQLite (`thesis_database.db`) to compare against AI scores:

```bash
curl -X POST "http://localhost:8000/api/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_id": "demo-8f3c2a1b-4d5e-6789-abcd-0123456789ef",
    "user_rating": 5,
    "feedback_text": "Strong AIDA hook and clean contrast on the square ad creative.",
    "prompt_strategy": "AIDA"
  }'
```

---

## Interactive Swagger Documentation

When running locally, explore and execute all endpoints interactively via FastAPI's built-in OpenAPI UI:

```text
http://localhost:8000/docs
```
