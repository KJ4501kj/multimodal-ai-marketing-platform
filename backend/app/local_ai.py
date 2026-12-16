import gc
from typing import Optional, List

from PIL import Image

try:
    import torch
    from diffusers import DiffusionPipeline, LTXPipeline
    from diffusers.utils import export_to_video
except Exception as import_error:
    torch = None
    DiffusionPipeline = None
    LTXPipeline = None
    export_to_video = None
    _DIFFUSION_IMPORT_ERROR = import_error
else:
    _DIFFUSION_IMPORT_ERROR = None

_flux_pipe = None
_ltx_video_pipe = None


def get_flux_pipeline():
    """Loads FLUX into VRAM with strict memory limits for local image generation."""
    global _flux_pipe

    if torch is None or DiffusionPipeline is None:
        raise RuntimeError(
            'Local diffusion dependencies are not installed. Install torch and diffusers, '
            f'or use the renderer fallback. Original import error: {_DIFFUSION_IMPORT_ERROR}'
        )

    if _flux_pipe is None:
        print('Loading FLUX.2 [klein] 4B into VRAM...')
        _flux_pipe = DiffusionPipeline.from_pretrained(
            'black-forest-labs/FLUX.2-klein-4B',
            torch_dtype=torch.bfloat16,
        )
        _flux_pipe.enable_sequential_cpu_offload()
        _flux_pipe.vae.to(dtype=torch.bfloat16)
        _flux_pipe.vae.enable_tiling()
        _flux_pipe.vae.enable_slicing()
        print('FLUX.2 loaded with aggressive sequential offloading!')

    return _flux_pipe


def get_ltx_pipeline():
    """Loads LTX-Video into VRAM with strict memory limits for local video generation."""
    global _ltx_video_pipe

    if torch is None or LTXPipeline is None:
        raise RuntimeError('Local diffusion dependencies are missing. Please update diffusers.')

    if _ltx_video_pipe is None:
        print('Loading LTX-Video into VRAM...')
        _ltx_video_pipe = LTXPipeline.from_pretrained(
            "Lightricks/LTX-Video",
            torch_dtype=torch.bfloat16
        )
        _ltx_video_pipe.enable_model_cpu_offload()
        print('LTX-Video loaded successfully with CPU offloading!')

    return _ltx_video_pipe


def _clean_prompt(prompt: str, max_chars: int = 950) -> str:
    cleaned = ' '.join(str(prompt or '').replace('\n', ' ').split())
    return cleaned[:max_chars]


def generate_flux_image(prompt: str, width: int = 768, height: int = 768, seed: Optional[int] = None) -> Image.Image:
    """Generates a background/product image locally."""
    pipe = get_flux_pipeline()
    safe_prompt = _clean_prompt(prompt)
    
    # FIX: Replaced studio-forcing keywords with natural environment keywords
    enhanced_prompt = (
        f'{safe_prompt}, highly cohesive realistic environment, natural negative space (like sky, road, or soft shadows), '
        'professional commercial photography, 4k, cinematic lighting, fully integrated continuous background, '
        'not a poster, not a flyer, not a banner design, '
        'no readable text, no written words, no random letters, no typography, no watermark'
    )

    print(f'Generating image with guided prompt: {enhanced_prompt}')
    torch.cuda.empty_cache()
    gc.collect()

    generator = None
    if seed is not None:
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        generator = torch.Generator(device=device).manual_seed(int(seed) % (2**32))

    with torch.inference_mode():
        kwargs = {
            'prompt': enhanced_prompt,
            'height': height,
            'width': width,
            'guidance_scale': 1.0,
            'num_inference_steps': 4,
            'max_sequence_length': 256,
        }
        if generator is not None:
            kwargs['generator'] = generator
        image = pipe(**kwargs).images[0]

    torch.cuda.empty_cache()
    gc.collect()
    return image


def generate_marketing_video_frames(
    prompt: str, 
    seed: int = 42,
    target_duration_sec: int = 5,
    fps: int = 12
) -> List:
    """Generates an array containing short sequential image frames under safe isolated context states."""
    pipe = get_ltx_pipeline()

    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()

    torch.cuda.empty_cache()
    gc.collect()

    safe_prompt = _clean_prompt(prompt, max_chars=1000)
    
    # Inject high-end commercial photography tags and physics enforcements
    enhanced_prompt = (
        f"{safe_prompt}. Shot on Phantom Flex 4K, 1000fps slow motion, macro probe lens, "
        "perfectly lit, bright and clear, photorealistic 4k resolution, "
        "highly detailed, sharp focus, continuous single shot camera movement, "
        "smooth physics-accurate natural motion, high-end commercial product photography, octane render."
    )
    
    # Explicitly ban hands, assembly, and melting physics
    negative_prompt = (
        "hands, fingers, human interaction, assembly, scene cuts, quick edits, transition effects, flashing screens, dark screens, "
        "black screens, poorly lit environment, deep shadows, text overlays, floating words, "
        "watermarks, typography, letters, signatures, logos, morphing artifacts, melting geometry, "
        "distorted physical anatomy, mutated shapes, floating ingredients, plastic looking, blurry segments, out of focus framing."
    )
    
    generator = torch.Generator(device="cuda").manual_seed(int(seed) % (2**32))

    desired_frames = target_duration_sec * fps
    n_value = max(1, desired_frames // 8)
    safe_frame_count = (n_value * 8) + 1

    try:
        with torch.inference_mode():
            video_frames = pipe(
                prompt=enhanced_prompt,
                negative_prompt=negative_prompt,
                height=512, 
                width=768,  
                num_frames=safe_frame_count, 
                num_inference_steps=50,
                guidance_scale=4.5,
                generator=generator,
            ).frames[0]
            
        return video_frames
    
    except torch.cuda.OutOfMemoryError:
        print("VRAM boundary limit reached inside single scene generation context chunk. Attempting fallback downscaling...")
        torch.cuda.empty_cache()
        gc.collect()
        
        with torch.inference_mode():
            video_frames = pipe(
                prompt=enhanced_prompt,
                negative_prompt=negative_prompt,
                height=512, width=768,
                num_frames=33, # Compress temporal footprint layout frame budget step down safely
                num_inference_steps=35,
                guidance_scale=4.5,
                generator=generator,
            ).frames[0]
        return video_frames

    finally:
        torch.cuda.empty_cache()
        gc.collect()