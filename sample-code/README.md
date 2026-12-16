# Sample Code Highlights

This directory contains curated, self-contained excerpts illustrating the core engineering patterns implemented in the **AI Marketing Content Assistant** backend.

| File | Pattern Demonstrated | Source Module |
| :--- | :--- | :--- |
| [`goal_tone_prompt_engine.py`](./goal_tone_prompt_engine.py) | Deterministic Goal, Tone, Platform & Persuasion Strategy prompt engineering matrix | `backend/app/prompts.py` |
| [`luminance_aware_compositor.py`](./luminance_aware_compositor.py) | Variance-based negative-space quadrant detection, luminance contrast override, and soft scrim rendering | `backend/app/creative_renderer.py` |
| [`vram_safe_local_diffusion.py`](./vram_safe_local_diffusion.py) | Consumer-GPU VRAM management for `FLUX.2-klein-4B` and `LTX-Video` with CPU offloading, VAE tiling, and OOM recovery | `backend/app/local_ai.py` |
| [`ab_experiment_orchestrator.py`](./ab_experiment_orchestrator.py) | Concurrent `asyncio.gather` A/B prompt strategy experimentation with controlled variables and automated winner selection | `backend/app/ai_service.py` |
