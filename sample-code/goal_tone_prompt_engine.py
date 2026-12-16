"""
Sample Highlight: Deterministic Goal / Tone / Strategy Prompt Engine
Source: backend/app/prompts.py

Translates high-level business inputs (Campaign Goal, Brand Tone, Platform, and
Persuasion Framework) into structured copywriting and visual art-direction
guardrails before calling the LLM or diffusion pipelines.
"""

from typing import Any, Dict

STRATEGY_GUIDES: Dict[str, str] = {
    "Balanced": (
        "Use a balanced marketing approach: clear value, audience fit, "
        "visual appeal, and responsible claims."
    ),
    "AIDA": (
        "Use the AIDA framework: Attention (Hook), Interest (Fact/Detail), "
        "Desire (Benefit), Action (Clear CTA)."
    ),
    "PAS": (
        "Use the PAS framework: Problem (Identify pain point), Agitation "
        "(Worsen the pain point), Solution (Present the product)."
    ),
    "Benefit-Focused": (
        "Convert product features into direct emotional and practical benefits "
        'for the user. Emphasize "What is in it for me?".'
    ),
    "Trust-Focused": (
        "Prioritize credibility. Use professional language, emphasize reliability, "
        "transparency, and low-risk decision-making."
    ),
}

GOAL_GUIDES: Dict[str, Dict[str, str]] = {
    "Increase product awareness and online sales": {
        "objective": "make the product instantly understandable, memorable, and attractive enough to click or buy",
        "copy_angle": "awareness plus purchase motivation",
        "visual_goal": "hero product spotlight, recognizable brand/product presentation, premium ecommerce feel",
        "composition": "product should be the clear hero object with a clean CTA zone and strong scroll-stopping contrast",
        "cta_direction": "Discover it today",
    },
    "Generate leads": {
        "objective": "convince the audience to request information, sign up, book, or start a low-friction inquiry",
        "copy_angle": "lead capture with value exchange, clarity, and low risk",
        "visual_goal": "professional lead-generation ad, trust cues, calm layout, easy next-step feeling",
        "composition": "leave a clear visual area for a form-like CTA, demo card, or consultation prompt",
        "cta_direction": "Get started free",
    },
    "Launch a new product": {
        "objective": "create excitement, curiosity, and a clear sense that something new is being introduced",
        "copy_angle": "launch announcement with novelty, product reveal, and first-mover energy",
        "visual_goal": "new product reveal, spotlight, launch atmosphere, polished hero shot",
        "composition": "use reveal lighting, product-centered composition, and open space for a launch headline",
        "cta_direction": "See what is new",
    },
}

TONE_GUIDES: Dict[str, Dict[str, Any]] = {
    "Modern, friendly and motivating": {
        "voice": "clear, positive, energetic, approachable, and easy to understand",
        "visual_mood": "bright modern wellness/tech feeling, friendly energy, clean gradients",
        "typography": "rounded modern sans-serif, bold but not aggressive",
        "lighting": "soft bright studio light with gentle glow and fresh highlights",
        "palette": ["navy", "cyan", "magenta", "white"],
    },
    "Luxury and elegant": {
        "voice": "refined, minimal, premium, exclusive, and polished",
        "visual_mood": "high-end luxury advertising, elegant negative space, premium materials",
        "typography": "elegant serif or premium high-contrast typography",
        "lighting": "dramatic softbox lighting, glossy highlights, rich shadows",
        "palette": ["black", "gold", "cream", "white"],
    },
}


def resolve_creative_guidance(goal: str, tone: str, strategy: str = "Balanced") -> Dict[str, Any]:
    """Resolves deterministic copy and visual constraints for a campaign brief."""
    return {
        "strategy_instruction": STRATEGY_GUIDES.get(strategy, STRATEGY_GUIDES["Balanced"]),
        "goal_guide": GOAL_GUIDES.get(goal, GOAL_GUIDES["Increase product awareness and online sales"]),
        "tone_guide": TONE_GUIDES.get(tone, TONE_GUIDES["Modern, friendly and motivating"]),
    }
