"""
Sample Highlight: Luminance-Aware Ad Compositor
Source: backend/app/creative_renderer.py

Solves two common problems when overlaying marketing copy onto AI-generated
backgrounds:
1. Subject collision: Finds the quadrant with the lowest grayscale pixel
   variance (cleanest negative space) while protecting the central product zone.
2. Contrast failure: Measures quadrant luminance to automatically choose high-
   contrast light or dark typography paired with a directional gradient scrim.
"""

from typing import Tuple
from PIL import Image, ImageStat


def find_best_text_quadrant(image: Image.Image) -> Tuple[str, str, Tuple[int, int, int, int]]:
    """
    Evaluates four corner quadrants (capped at 48% height to avoid covering a
    centered hero product) and returns the region with minimum pixel variance.
    """
    width, height = image.size
    quadrants = {
        ("top", "left"): (0, 0, int(width * 0.60), int(height * 0.48)),
        ("top", "right"): (int(width * 0.40), 0, width, int(height * 0.48)),
        ("bottom", "left"): (0, int(height * 0.52), int(width * 0.60), height),
        ("bottom", "right"): (int(width * 0.40), int(height * 0.52), width, height),
    }

    gray = image.convert("L")
    best_quad = ("top", "left")
    best_box = quadrants[best_quad]
    min_variance = float("inf")

    for quad_key, box in quadrants.items():
        region = gray.crop(box)
        variance = ImageStat.Stat(region).var[0]
        if variance < min_variance:
            min_variance = variance
            best_quad = quad_key
            best_box = box

    v_align, h_align = best_quad
    return v_align, h_align, best_box


def compute_safe_contrast_colors(
    image: Image.Image, text_box: Tuple[int, int, int, int]
) -> dict:
    """
    Computes mean luminance inside the chosen text quadrant and overrides text
    and scrim colors to guarantee legibility across bright or dark scenes.
    """
    region = image.convert("L").crop(text_box)
    mean_luminance = ImageStat.Stat(region).mean[0]
    is_bright = mean_luminance > 140

    return {
        "mean_luminance": round(mean_luminance, 2),
        "is_bright": is_bright,
        "headline_color": "#0f172a" if is_bright else "#ffffff",
        "body_color": "#334155" if is_bright else "#f8fafc",
        "scrim_rgb": (255, 255, 255) if is_bright else (10, 15, 28),
    }
