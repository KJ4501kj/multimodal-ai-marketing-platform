"""
Sample Highlight: VRAM-Constrained Local Diffusion & Video Pipeline
Source: backend/app/local_ai.py

Demonstrates how black-forest-labs/FLUX.2-klein-4B (image) and
Lightricks/LTX-Video (video) are executed safely on consumer GPUs using
bfloat16 precision, sequential/model CPU offloading, VAE tiling/slicing,
and automatic CUDA OutOfMemoryError downscaling.
"""

import gc
from typing import List, Optional

import torch
from diffusers import DiffusionPipeline, LTXPipeline


def load_vram_safe_flux() -> DiffusionPipeline:
    """Loads FLUX.2-klein-4B with aggressive CPU offloading and VAE tiling."""
    pipe = DiffusionPipeline.from_pretrained(
        "black-forest-labs/FLUX.2-klein-4B",
        torch_dtype=torch.bfloat16,
    )
    pipe.enable_sequential_cpu_offload()
    pipe.vae.to(dtype=torch.bfloat16)
    pipe.vae.enable_tiling()
    pipe.vae.enable_slicing()
    return pipe


def generate_video_scene_with_oom_fallback(
    pipe: LTXPipeline,
    prompt: str,
    negative_prompt: str,
    target_duration_sec: int = 5,
    fps: int = 12,
    seed: int = 42,
) -> List:
    """
    Enforces LTX-Video's (8n + 1) frame constraint and gracefully falls back
    to a smaller temporal footprint if a CUDA OOM error occurs.
    """
    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()

    desired_frames = target_duration_sec * fps
    safe_frame_count = (max(1, desired_frames // 8) * 8) + 1
    generator = torch.Generator(device="cuda").manual_seed(seed % (2**32))

    try:
        with torch.inference_mode():
            return pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                height=512,
                width=768,
                num_frames=safe_frame_count,
                num_inference_steps=50,
                guidance_scale=4.5,
                generator=generator,
            ).frames[0]
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        gc.collect()
        with torch.inference_mode():
            return pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                height=512,
                width=768,
                num_frames=33,  # Safe compressed temporal budget
                num_inference_steps=35,
                guidance_scale=4.5,
                generator=generator,
            ).frames[0]
    finally:
        torch.cuda.empty_cache()
        gc.collect()
