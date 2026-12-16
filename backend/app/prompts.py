from typing import Any, Dict

from app.models import CampaignInput

STRATEGY_GUIDES = {
    'Balanced': 'Use a balanced marketing approach: clear value, audience fit, visual appeal, and responsible claims.',
    'AIDA': 'Use the AIDA framework: Attention (Hook), Interest (Fact/Detail), Desire (Benefit), Action (Clear CTA).',
    'PAS': 'Use the PAS framework: Problem (Identify pain point), Agitation (Worsen the pain point), Solution (Present the product).',
    'Benefit-Focused': 'Convert product features into direct emotional and practical benefits for the user. Emphasize "What is in it for me?".',
    'Trust-Focused': 'Prioritize credibility. Use professional language, emphasize reliability, transparency, and low-risk decision-making.',
}

GOAL_GUIDES: Dict[str, Dict[str, Any]] = {
    'Increase product awareness and online sales': {
        'objective': 'make the product instantly understandable, memorable, and attractive enough to click or buy',
        'copy_angle': 'awareness plus purchase motivation',
        'headline_angle': 'clear product discovery with a benefit-led promise',
        'visual_goal': 'hero product spotlight, recognizable brand/product presentation, clear benefit cues, premium ecommerce feel',
        'composition': 'product should be the clear hero object with a clean CTA zone and strong scroll-stopping contrast',
        'cta_direction': 'Discover it today',
        'overlay_focus': 'main benefit plus soft sales CTA',
    },
    'Generate leads': {
        'objective': 'convince the audience to request information, sign up, book, or start a low-friction inquiry',
        'copy_angle': 'lead capture with value exchange, clarity, and low risk',
        'headline_angle': 'invite the user to get a useful result or start a simple next step',
        'visual_goal': 'professional lead-generation ad, form/demo/contact concept, trust cues, calm layout, easy next-step feeling',
        'composition': 'leave a clear visual area for a form-like CTA, checklist, demo card, or consultation prompt',
        'cta_direction': 'Get started free',
        'overlay_focus': 'lead magnet or simple next step',
    },
    'Launch a new product': {
        'objective': 'create excitement, curiosity, and a clear sense that something new is being introduced',
        'copy_angle': 'launch announcement with novelty, product reveal, and first-mover energy',
        'headline_angle': 'new arrival / now launched / meet the product',
        'visual_goal': 'new product reveal, spotlight, launch atmosphere, polished hero shot, fresh and energetic introduction',
        'composition': 'use reveal lighting, product-centered composition, and open space for a launch headline',
        'cta_direction': 'See what is new',
        'overlay_focus': 'new launch announcement',
    },
    'Improve brand trust': {
        'objective': 'increase credibility, reduce doubt, and make the brand feel reliable and safe to choose',
        'copy_angle': 'trust-building with proof, transparency, quality, and reliability',
        'headline_angle': 'confidence, reliability, and professional reassurance',
        'visual_goal': 'clean trustworthy brand image, credible environment, professional lighting, quality cues, calm premium layout',
        'composition': 'use stable symmetrical composition, minimal distractions, and space for proof/trust statements',
        'cta_direction': 'Choose with confidence',
        'overlay_focus': 'quality, reliability, or proof cue',
    },
    'Promote a discount campaign': {
        'objective': 'make the offer immediately visible and encourage fast action without looking cheap or spammy',
        'copy_angle': 'offer-driven urgency with a clear discount reason and simple conversion message',
        'headline_angle': 'limited-time offer, launch discount, or special deal',
        'visual_goal': 'bold promotional ad, visible offer zone, energetic product shot, clean sale campaign layout',
        'composition': 'reserve a high-contrast area for discount/offer text and keep the product clearly visible',
        'cta_direction': 'Claim the offer',
        'overlay_focus': 'discount or limited-time offer',
    },
}

DEFAULT_GOAL_GUIDE = {
    'objective': 'turn the business brief into a useful, relevant, and professional marketing asset',
    'copy_angle': 'balanced marketing message',
    'headline_angle': 'clear benefit and simple next step',
    'visual_goal': 'professional advertising visual with clear product focus and conversion-friendly negative space',
    'composition': 'keep the product clear, the layout clean, and the CTA area easy to read',
    'cta_direction': 'Learn more',
    'overlay_focus': 'main benefit and CTA',
}

TONE_GUIDES: Dict[str, Dict[str, Any]] = {
    'Modern, friendly and motivating': {
        'voice': 'clear, positive, energetic, approachable, and easy to understand',
        'visual_mood': 'bright modern wellness/tech feeling, friendly energy, clean gradients, optimistic atmosphere',
        'typography': 'rounded modern sans-serif, bold but not aggressive',
        'lighting': 'soft bright studio light with gentle glow and fresh highlights',
        'composition': 'open modern layout with soft shapes, youthful polish, and uplifting color accents',
        'palette': ['navy', 'cyan', 'magenta', 'white'],
    },
    'Professional and trustworthy': {
        'voice': 'confident, precise, credible, calm, and business-ready',
        'visual_mood': 'clean corporate premium look, stable composition, calm authority, credible product presentation',
        'typography': 'clean bold professional sans-serif with strong readability',
        'lighting': 'balanced studio lighting, crisp shadows, realistic contrast',
        'composition': 'structured grid layout, subtle gradients, proof-oriented space, no playful clutter',
        'palette': ['navy', 'blue', 'slate', 'white'],
    },
    'Luxury and elegant': {
        'voice': 'refined, minimal, premium, exclusive, and polished',
        'visual_mood': 'high-end luxury advertising, elegant negative space, premium materials, refined contrast',
        'typography': 'elegant serif or premium high-contrast typography',
        'lighting': 'dramatic softbox lighting, glossy highlights, rich shadows',
        'composition': 'minimal luxury layout, product as hero, generous empty space, no busy effects',
        'palette': ['black', 'gold', 'cream', 'white'],
    },
    'Funny and casual': {
        'voice': 'playful, simple, light, relatable, and informal',
        'visual_mood': 'colorful casual social ad, playful props, friendly humor, energetic everyday scene',
        'typography': 'bold rounded typography with friendly spacing',
        'lighting': 'bright cheerful lighting with vibrant contrast',
        'composition': 'dynamic playful composition, expressive product scene, clear readable empty area',
        'palette': ['purple', 'pink', 'yellow', 'white'],
    },
    'Emotional and storytelling': {
        'voice': 'warm, human, sincere, narrative, and benefit-connected',
        'visual_mood': 'warm lifestyle storytelling scene, human-centered mood, authentic emotion, soft cinematic depth',
        'typography': 'warm elegant readable typography with soft hierarchy',
        'lighting': 'golden-hour or soft natural light with emotional warmth',
        'composition': 'lifestyle scene with meaningful context, product connected to real user moment, calm negative space',
        'palette': ['brown', 'orange', 'cream', 'white'],
    },
}

DEFAULT_TONE_GUIDE = {
    'voice': 'clear, helpful, professional, and audience-friendly',
    'visual_mood': 'clean professional advertising look with strong product clarity',
    'typography': 'modern readable typography',
    'lighting': 'professional studio lighting',
    'composition': 'balanced commercial layout with product focus and negative space',
    'palette': ['navy', 'cyan', 'white', 'slate'],
}

PLATFORM_GUIDES: Dict[str, Dict[str, str]] = {
    'Instagram': {
        'copy': 'short, visually punchy, mobile-first, with tasteful emoji only when useful',
        'composition': 'square and portrait social feed composition, strong hook area, clean CTA zone, scroll-stopping product hero',
    },
    'LinkedIn': {
        'copy': 'professional, concise, benefit-driven, credible, and low-hype',
        'composition': 'business-oriented clean banner/post, structured layout, calm trust cues, premium corporate visual language',
    },
    'TikTok': {
        'copy': 'fast, simple, energetic, direct, and trend-aware without being childish',
        'composition': 'vertical-first dynamic composition, energetic motion feeling, bold subject, clear hook area',
    },
    'Facebook': {
        'copy': 'community-friendly, clear, accessible, and benefit-led',
        'composition': 'social feed ad composition, approachable product/lifestyle context, strong but friendly CTA area',
    },
    'Email Campaign': {
        'copy': 'clear subject line, trustworthy body copy, and direct CTA',
        'composition': 'email hero banner composition, wide clean headline area, product or lifestyle visual on one side',
    },
}

DEFAULT_PLATFORM_GUIDE = {
    'copy': 'clear, concise, and platform-appropriate',
    'composition': 'professional digital ad layout with strong product focus and clean CTA space',
}


def _read(data: CampaignInput | Dict[str, Any], key: str, default: str = '') -> str:
    if isinstance(data, dict):
        value = data.get(key, default)
    else:
        value = getattr(data, key, default)
    return '' if value is None else str(value).strip()


def _guide_for(value: str, guides: Dict[str, Dict[str, Any]], default: Dict[str, Any]) -> Dict[str, Any]:
    normalized = (value or '').strip().lower()
    for key, guide in guides.items():
        if normalized == key.lower():
            return guide
    for key, guide in guides.items():
        key_lower = key.lower()
        if normalized and (normalized in key_lower or key_lower in normalized):
            return guide
    return default


def get_goal_tone_guidance(data: CampaignInput | Dict[str, Any]) -> Dict[str, Any]:
    goal_value = _read(data, 'campaign_goal', 'Increase sales')
    tone_value = _read(data, 'tone', 'Friendly and professional')
    platform_value = _read(data, 'platform', 'Instagram')

    return {
        'goal_value': goal_value,
        'tone_value': tone_value,
        'platform_value': platform_value,
        'goal': _guide_for(goal_value, GOAL_GUIDES, DEFAULT_GOAL_GUIDE),
        'tone': _guide_for(tone_value, TONE_GUIDES, DEFAULT_TONE_GUIDE),
        'platform': _guide_for(platform_value, PLATFORM_GUIDES, DEFAULT_PLATFORM_GUIDE),
    }


def _shorten(text: str, max_len: int) -> str:
    text = ' '.join(str(text or '').split())
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + '…'


def build_image_prompt(
    data: CampaignInput | Dict[str, Any],
    strategy: str = 'Balanced',
    headline: str | None = None,
    body: str | None = None,
) -> str:
    guidance = get_goal_tone_guidance(data)
    goal = guidance['goal']
    tone = guidance['tone']
    platform = guidance['platform']

    brand = _read(data, 'brand_name', 'Brand')
    product = _read(data, 'product_name', 'Product')
    description = _shorten(_read(data, 'product_description'), 170)
    audience = _shorten(_read(data, 'target_audience'), 150)
    benefits = _shorten(_read(data, 'key_benefits') or 'main product benefits', 150)
    visual_style = _read(data, 'desired_visual_style') or tone['visual_mood']
    reference = _read(data, 'competitor_or_reference') or 'no specific reference brand; keep it original'
    special_offer = _read(data, 'special_offer') or 'no special offer'

    prompt_parts = [
        f"Selected campaign goal: {guidance['goal_value']}.",
        f"Selected tone: {guidance['tone_value']}.",
        f"Create a professional {guidance['platform_value']} advertising image for {product} by {brand}.",
        f"Marketing purpose: {goal['objective']}.",
        f"Visual goal: {goal['visual_goal']}.",
        f"Mood and style: {tone['visual_mood']}.",
        f"Audience: {audience}.",
        f"Product context: {description}.",
        f"Benefits to communicate visually: {benefits}.",
        f"Offer context: {special_offer}.",
        f"Desired visual style: {visual_style}.",
        f"Reference style direction: {reference}.",
        f"Composition: {platform['composition']}; {goal['composition']}; {tone['composition']}.",
        # FIX: Changed to "atmospheric color grading" so it doesn't paint the floor white
        f"Lighting and color: {tone['lighting']}; atmospheric color grading should subtly incorporate {', '.join(tone['palette'])}.",
        f"Typography mood for overlay text: {tone['typography']}.",
        f"Prompt strategy: {strategy}.",
        # FIX: Explicit instructions for environmental blending
        "Generate a highly cohesive, realistic scene. The background must be fully integrated (e.g., do NOT place an outdoor car on an indoor white studio floor).",
        "Create natural negative space (like an out-of-focus sky, empty road, or deep shadows) where the app can later overlay text.",
        "This must NOT look like a finished poster, flyer, UI screenshot, magazine ad, or banner template.",
        "Do not generate fake readable words, random letters, typography, captions, watermarks, signatures, or extra logo text inside the background.",
    ]

    if headline:
        prompt_parts.append(
            "Leave clean blank space for a short headline that the app will add later. "
            "Do not draw or imitate that headline in the generated background."
        )
    if body:
        prompt_parts.append(
            "Leave clean blank space for a short body text or CTA that the app will add later. "
            "Do not draw or imitate body copy, buttons, labels, or any readable text."
        )

    return ' '.join(prompt_parts)


def build_campaign_prompt(data: CampaignInput, strategy: str = 'Balanced') -> str:
    strategy_name = strategy or data.generation_strategy or 'Balanced'
    strategy_guide = STRATEGY_GUIDES.get(strategy_name, STRATEGY_GUIDES['Balanced'])
    guidance = get_goal_tone_guidance(data)
    goal = guidance['goal']
    tone = guidance['tone']
    platform = guidance['platform']
    base_image_prompt = build_image_prompt(data, strategy_name)

    target_duration = getattr(data, 'video_duration', 8)
    calculated_scenes = max(1, target_duration // 5)

    return f"""
You are an elite AI Marketing Strategist and AI Art Director. Your task is to generate highly persuasive, structurally sound marketing assets for a bachelor thesis prototype.
You MUST format your entire response as a single, valid JSON object. Do NOT include markdown blocks, greetings, or explanations outside the JSON.

---
STRATEGY & FRAMEWORK
Selected Strategy: {strategy_name}
Instructions: {strategy_guide}

---
SMART PERSONALIZATION FROM USER SELECTIONS
Selected Goal: {data.campaign_goal}
Goal objective: {goal['objective']}
Goal copy angle: {goal['copy_angle']}
Goal visual requirement: {goal['visual_goal']}
Goal CTA direction: {goal['cta_direction']}

Selected Tone: {data.tone}
Tone of voice: {tone['voice']}
Tone visual mood: {tone['visual_mood']}
Tone typography: {tone['typography']}
Tone lighting: {tone['lighting']}
Tone color palette: {', '.join(tone['palette'])}

Selected Platform: {data.platform}
Platform copy style: {platform['copy']}
Platform visual composition: {platform['composition']}

---
BUSINESS BRIEF
Brand Name: {data.brand_name}
Product Name: {data.product_name}
Description: {data.product_description}
Target Audience: {data.target_audience}
Campaign Goal: {data.campaign_goal}
Tone of Voice: {data.tone}
Target Platform: {data.platform}
Language: {data.language}
Special Offer: {data.special_offer or 'None'}
Key Benefits: {data.key_benefits or 'Not specified'}
Desired Visual Style: {data.desired_visual_style or 'Not specified'}
Competitor or Reference Style: {data.competitor_or_reference or 'None'}
Requested Video Total Duration: {target_duration} Seconds

---
IMAGE PROMPT BASELINE
The final image_prompt must follow this baseline and adapt it creatively:
{base_image_prompt}

---
RULES & CONSTRAINTS
1. Strictly follow the selected strategy ({strategy_name}). The copy MUST reflect this psychological framework.
2. Strictly follow the selected Goal ({data.campaign_goal}). The ad must clearly serve that purpose.
3. Strictly follow the selected Tone ({data.tone}). The wording, mood, colors, typography direction, and visual style must clearly feel like this tone.
4. Platform Context: You are writing specifically for {data.platform}. Format the social_caption with spacing and emojis appropriate for {data.platform}; avoid emojis for professional contexts if they weaken credibility.
5. GRAPHICS LIMIT: The `ad_body` MUST be extremely concise (under 150 characters). It should strictly focus on a brief product description and the special offer.
6. Ensure high conversion potential. The Call to Action must match the selected Goal and must be punchy and clear.
7. `image_prompt` must be highly detailed and optimized for an AI image generator. It MUST describe a background-only visual scene. CRITICAL: Do NOT include the brand name, product name, offer numbers (e.g., '15%'), or ANY readable text in the `image_prompt`. The AI generator will misspell them and ruin the background! Describe ONLY the visual layout and objects.
8. `color_palette` must match the selected Tone. Use four simple color names.
9. `image_idea` and `design_direction` must explain how the selected Goal and Tone are translated into the visual ad.
10. `evaluation` scores must be honest integers (0-100).
11. `research_notes` must analyze why this prompt strategy, Goal, and Tone combination succeeded or failed.
12. Use only safe, factual, and non-misleading marketing claims.
13. DESIGN RULES: Act as an Art Director. Choose a `font_family`, `text_alignment`, and output exact hex codes for colors.
14. MULTI-SCENE VIDEO PROMPT RULE: You must generate exactly {calculated_scenes} distinct scene strings inside the `video_generation_prompts` JSON array field to span the requested {target_duration} seconds framework. Each entry must represent one isolated chronological visual slice (targeting roughly 5 seconds of footage). Each entry MUST describe a single continuous camera tracking sequence. For physical products or food, use terms like "macro probe lens", "slow motion", and "shallow depth of field". DO NOT include human hands, assembly actions, or complex physical interactions, as these cause AI morphing. Describe the subject in a completed, static state while the camera moves smoothly around it. Absolute ban on strings containing text overlay metrics, scene title indicators, audio notes, or cut changes.

Use EXACTLY this JSON schema:
{{
  "campaign_title": "String",
  "positioning_statement": "String",
  "social_hook": "String",
  "social_caption": "String",
  "social_post_short": "String",
  "sales_email_subject": "String",
  "sales_email_body": "String",
  "product_description": "String",
  "ad_headline": "String",
  "ad_subheadline": "String",
  "ad_body": "String",
  "image_idea": "String",
  "image_prompt": "String",
  "image_overlay_text": ["String", "String", "String"],
  "design_direction": "String",
  "color_palette": ["String", "String", "String", "String"],
  "font_family": "String",
  "text_alignment": "String",
  "headline_color": "String",
  "body_color": "String",
  "accent_color": "String",
  "video_storyboard": ["String", "String", "String", "String"],
  "video_generation_prompts": ["String"],
  "hashtags": ["String", "String", "String", "String", "String"],
  "call_to_action": "String",
  "content_calendar": ["String", "String", "String"],
  "evaluation": {{
    "relevance": 0,
    "creativity": 0,
    "clarity": 0,
    "brand_fit": 0,
    "conversion_potential": 0,
    "ethical_safety": 0,
    "overall": 0
  }},
  "research_notes": {{
    "generation_approach": "String",
    "persuasion_framework": "String",
    "why_this_should_work": "String",
    "testing_recommendation": "String",
    "risks_and_limitations": "String"
  }},
  "improvement_tips": ["String", "String", "String"]
}}
"""