import asyncio
import json
import os
import re
from typing import Any, Dict, List

from google import genai
from google.genai import types

from app.config import get_settings
from app.creative_renderer import create_creative_assets
from app.models import (
    CampaignExperimentOutput,
    CampaignInput,
    CampaignOutput,
    CreativeAssets,
    EvaluationScores,
    ResearchNotes,
)
from app.prompts import build_campaign_prompt, build_image_prompt, get_goal_tone_guidance


def _extract_json(text: str) -> Dict[str, Any]:
    if not text:
        raise ValueError('Gemini returned an empty response.')

    cleaned = text.strip()
    cleaned = re.sub(r'^`{3}(?:json)?', '', cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r'`{3}$', '', cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', cleaned, flags=re.DOTALL)
        if not match:
            raise ValueError('Failed to parse JSON from AI response.')
        return json.loads(match.group(0))


def _strategy_defaults(strategy: str) -> Dict[str, str]:
    strategies = {
        'AIDA': {
            'hook': 'Stop scrolling. This is built for your next step.',
            'headline': 'Meet the smarter way forward',
            'framework': 'AIDA: Attention, Interest, Desire, Action',
            'summary': 'The copy first grabs attention, then builds desire and ends with a clear action.',
        },
        'PAS': {
            'hook': 'Still dealing with the same daily problem?',
            'headline': 'Solve the problem before it slows you down',
            'framework': 'PAS: Problem, Agitation, Solution',
            'summary': 'The copy highlights a pain point, increases urgency, and presents the product as the solution.',
        },
        'Benefit-Focused': {
            'hook': 'More value in less effort.',
            'headline': 'Benefits you can feel every day',
            'framework': 'Benefit-led messaging',
            'summary': 'The copy translates features into direct customer benefits.',
        },
        'Trust-Focused': {
            'hook': 'Clear, reliable, and made for real use.',
            'headline': 'Choose with confidence',
            'framework': 'Trust-focused messaging',
            'summary': 'The copy emphasizes clarity, reliability, and lower decision risk.',
        },
    }
    return strategies.get(strategy, {
        'hook': 'Small change. Stronger results.',
        'headline': 'Upgrade your next campaign',
        'framework': 'Balanced marketing approach',
        'summary': 'The copy balances clarity, benefits, visual direction, and conversion intent.',
    })


def _safe_score(value: Any, default: int) -> int:
    try:
        return max(0, min(100, int(value)))
    except (TypeError, ValueError):
        return default


def _short(text: Any, max_len: int = 180) -> str:
    value = ' '.join(str(text or '').split())
    if len(value) <= max_len:
        return value
    return value[: max_len - 1].rstrip() + '…'


def _merge_palette(primary: List[str], secondary: List[Any] | None) -> List[str]:
    merged: List[str] = []
    for item in [*(primary or []), *((secondary or []))]:
        color = str(item).strip().lower()
        if color and color not in merged:
            merged.append(color)
    return (merged + ['navy', 'cyan', 'white', 'slate'])[:4]


def _goal_based_headline(data: CampaignInput, strategy_headline: str) -> str:
    goal = data.campaign_goal.lower()
    if 'lead' in goal:
        return f'Start smarter with {data.product_name}'
    if 'launch' in goal or 'new product' in goal:
        return f'Meet the new {data.product_name}'
    if 'trust' in goal:
        return f'Choose {data.product_name} with confidence'
    if 'discount' in goal or 'offer' in goal:
        return f'{data.product_name} offer is live'
    if 'awareness' in goal or 'sales' in goal:
        return f'Discover {data.product_name}'
    return strategy_headline


def _goal_based_cta(data: CampaignInput, fallback: str) -> str:
    guidance = get_goal_tone_guidance(data)
    goal = data.campaign_goal.lower()
    if data.special_offer and ('discount' in goal or 'offer' in goal or 'sales' in goal):
        return 'Claim the offer'
    return guidance['goal'].get('cta_direction') or fallback


def _guided_image_idea(data: CampaignInput) -> str:
    guidance = get_goal_tone_guidance(data)
    return (
        f"A {data.platform} advertising creative focused on '{data.campaign_goal}', using a "
        f"'{data.tone}' mood. Visually it should show {guidance['goal']['visual_goal']} with "
        f"{guidance['tone']['visual_mood']} and enough negative space for headline and CTA overlay."
    )


def _guided_design_direction(data: CampaignInput) -> str:
    guidance = get_goal_tone_guidance(data)
    return (
        f"Translate the Goal into composition: {guidance['goal']['composition']}. "
        f"Translate the Tone into style: {guidance['tone']['composition']}, "
        f"{guidance['tone']['lighting']}, and {guidance['tone']['typography']}. "
        f"Use a {data.platform}-ready layout with a readable headline zone and product-focused visual hierarchy."
    )


def _smart_overlay(parsed: Dict[str, Any], data: CampaignInput, cta: str) -> List[str]:
    raw_overlay = parsed.get('image_overlay_text') or []
    overlay = [str(item).strip() for item in raw_overlay if str(item).strip()]

    if not overlay:
        social_hook = str(parsed.get('social_hook') or '').strip()
        if social_hook:
            overlay.append(social_hook)

    if data.special_offer and ('discount' in data.campaign_goal.lower() or 'offer' in data.campaign_goal.lower()):
        overlay.append(data.special_offer)

    guidance = get_goal_tone_guidance(data)
    overlay.append(guidance['goal']['overlay_focus'])
    overlay.append(cta)

    cleaned: List[str] = []
    for item in overlay:
        text = _short(item, 62)
        if text and text not in cleaned:
            cleaned.append(text)
    return cleaned[:3] or ['High-impact creative', cta]


def _final_image_prompt(parsed: Dict[str, Any], data: CampaignInput, strategy: str) -> str:
    ai_prompt = _short(parsed.get('image_prompt') or '', 520)
    base_prompt = build_image_prompt(
        data,
        strategy=strategy,
        headline=parsed.get('ad_headline'),
        body=parsed.get('ad_body'),
    )
    if ai_prompt:
        return f'{base_prompt} AI creative refinement: {ai_prompt}'
    return base_prompt


async def _mock_campaign(data: CampaignInput, reason: str = 'Demo mode', strategy: str = 'Balanced') -> CampaignOutput:
    defaults = _strategy_defaults(strategy)
    guidance = get_goal_tone_guidance(data)
    goal = guidance['goal']
    tone = guidance['tone']

    base_tags = ['#MarketingAI', '#CreativeAds', '#DigitalSales', '#BrandGrowth', '#ContentStrategy']
    strategy_bonus = {
        'AIDA': (90, 87, 88, 86, 89, 91, 89),
        'PAS': (87, 84, 88, 84, 88, 90, 87),
        'Benefit-Focused': (91, 82, 91, 88, 86, 93, 89),
        'Trust-Focused': (88, 80, 92, 91, 82, 95, 88),
    }.get(strategy, (88, 84, 90, 86, 84, 93, 88))

    headline = _goal_based_headline(data, defaults['headline'])
    cta = _goal_based_cta(data, 'Start your campaign today')
    ad_body = _short(
        f"{goal['copy_angle'].capitalize()} for {data.target_audience}. "
        f"{data.special_offer or data.key_benefits or defaults['summary']}",
        190,
    )

    campaign = CampaignOutput(
        input=data,
        prompt_strategy=strategy,
        campaign_title=f'{data.product_name} {strategy} Campaign',
        positioning_statement=(
            f"{data.brand_name} positions {data.product_name} for {data.target_audience} with a "
            f"{data.tone.lower()} message designed to {goal['objective']}."
        ),
        social_hook=_short(f"{defaults['hook']} {headline}", 120),
        social_caption=(
            f"{headline}\n\n"
            f"{data.product_name} by {data.brand_name} is created for {data.target_audience}. "
            f"This campaign focuses on {data.campaign_goal.lower()} with a {data.tone.lower()} tone. "
            f"{data.special_offer or data.key_benefits or ''}\n\n{cta}"
        ).strip(),
        social_post_short=_short(f"{defaults['summary']} The visual direction follows {tone['visual_mood']}.", 180),
        sales_email_subject=f'{headline}: {data.product_name}',
        sales_email_body=(
            f"Hello,\n\n{headline}\n\n"
            f"{data.product_name} from {data.brand_name} is created for {data.target_audience}. "
            f"It supports {data.campaign_goal.lower()} by highlighting {data.key_benefits or 'clear everyday value'}.\n\n"
            f"{data.special_offer or 'Take a closer look and see how it fits your needs.'}\n\n"
            f"{cta}\n\nBest regards,\n{data.brand_name} Team"
        ),
        product_description=(
            f"{data.product_name} is a marketing-ready offer from {data.brand_name} created for "
            f"{data.target_audience}. {data.product_description}"
        ),
        ad_headline=headline,
        ad_subheadline=_short(f"Built for {data.campaign_goal.lower()} with a {data.tone.lower()} feel.", 100),
        ad_body=ad_body,
        image_idea=_guided_image_idea(data),
        image_prompt=build_image_prompt(data, strategy=strategy, headline=headline, body=ad_body),
        image_overlay_text=[headline, data.special_offer or goal['overlay_focus'], cta][:3],
        design_direction=_guided_design_direction(data),
        color_palette=tone['palette'],
        
        font_family='modern' if 'luxury' not in data.tone.lower() else 'luxury',
        text_alignment='left',
        headline_color='#0f172a',
        body_color='#334155',
        accent_color=tone['palette'][1] if len(tone['palette']) > 1 else '#3b82f6',

        video_storyboard=[
            f"Scene 1: Open with the selected goal: {data.campaign_goal}; show the audience context clearly.",
            f"Scene 2: Reveal {data.product_name} in a {data.tone.lower()} visual mood.",
            f"Scene 3: Show the main benefit: {data.key_benefits or data.product_description}.",
            f"Scene 4: End with {data.brand_name}, the offer, and CTA: {cta}.",
        ],
        video_generation_prompts=[
            f"A continuous cinematic slider tracking shot of {data.product_name} in a clear {data.tone.lower()} light studio setting.",
            f"A slow majestic panning camera shot zooming toward {data.product_name} detailing premium construction."
        ],
        hashtags=base_tags,
        call_to_action=cta,
        content_calendar=[
            f'Day 1: Launch post using the {strategy} angle, Goal: {data.campaign_goal}.',
            f'Day 2: Visual post in a {data.tone.lower()} tone with benefit proof.',
            f'Day 3: CTA reminder focused on: {cta}.',
        ],
        evaluation=EvaluationScores(
            relevance=strategy_bonus[0],
            creativity=strategy_bonus[1],
            clarity=strategy_bonus[2],
            brand_fit=strategy_bonus[3],
            conversion_potential=strategy_bonus[4],
            ethical_safety=strategy_bonus[5],
            overall=strategy_bonus[6],
        ),
        research_notes=ResearchNotes(
            generation_approach=(
                f"Generated with the {strategy} prompt strategy and deterministic Goal/Tone guidance. "
                f"Goal='{data.campaign_goal}' controls message purpose; Tone='{data.tone}' controls voice and visual mood."
            ),
            persuasion_framework=defaults['framework'],
            why_this_should_work=(
                f"The output connects {data.product_name} to {goal['objective']} and uses "
                f"{tone['visual_mood']} to make the ad feel aligned with the selected tone."
            ),
            testing_recommendation='Compare Goal/Tone combinations against human ratings and AI quality scores.',
            risks_and_limitations='Mock or AI-generated output may still need human review for factual accuracy, compliance, and brand fit.',
        ),
        improvement_tips=[
            'Add real customer proof or ratings only if they are true and available.',
            'Test at least two Goal/Tone combinations to compare audience response.',
            'Use real brand colors and product images in final production creatives.',
        ],
        generated_by='mock-local',
        note=f'{reason}. Add GEMINI_API_KEY in backend/.env to use the real Gemini API.',
    )

    assets = await asyncio.to_thread(create_creative_assets, campaign.model_dump())
    campaign.creative_assets = CreativeAssets(**assets)
    return campaign


def _normalize_campaign(parsed: Dict[str, Any], data: CampaignInput, strategy: str) -> Dict[str, Any]:
    guidance = get_goal_tone_guidance(data)
    goal = guidance['goal']
    tone = guidance['tone']

    hashtags = parsed.get('hashtags') or ['#MarketingAI', '#DigitalSales', '#CreativeAds', '#BrandStrategy', '#AIContent']
    color_palette = _merge_palette(tone.get('palette', []), parsed.get('color_palette'))
    cta = parsed.get('call_to_action') or _goal_based_cta(data, 'Learn more')
    overlay = _smart_overlay(parsed, data, cta)
    research = parsed.get('research_notes') or {}
    evaluation = parsed.get('evaluation') or {}

    default_scores = {
        'relevance': _safe_score(evaluation.get('relevance'), 88),
        'creativity': _safe_score(evaluation.get('creativity'), 84),
        'clarity': _safe_score(evaluation.get('clarity'), 88),
        'brand_fit': _safe_score(evaluation.get('brand_fit'), 86),
        'conversion_potential': _safe_score(evaluation.get('conversion_potential'), 84),
        'ethical_safety': _safe_score(evaluation.get('ethical_safety'), 90),
        'overall': _safe_score(evaluation.get('overall'), 86),
    }

    image_idea = parsed.get('image_idea') or _guided_image_idea(data)
    if data.campaign_goal.lower() not in image_idea.lower():
        image_idea = f"{image_idea} Goal translation: {goal['visual_goal']}"
    if data.tone.lower() not in image_idea.lower():
        image_idea = f"{image_idea} Tone translation: {tone['visual_mood']}"

    design_direction = parsed.get('design_direction') or _guided_design_direction(data)
    if data.campaign_goal.lower() not in design_direction.lower() or data.tone.lower() not in design_direction.lower():
        design_direction = f"{design_direction} Selected Goal='{data.campaign_goal}' and selected Tone='{data.tone}' must stay visible."

    # Validate video prompt targets
    parsed_prompts = parsed.get('video_generation_prompts') or parsed.get('video_generation_prompt')
    if isinstance(parsed_prompts, str):
        video_prompts = [parsed_prompts]
    elif isinstance(parsed_prompts, list):
        video_prompts = [str(p) for p in parsed_prompts if str(p).strip()]
    else:
        video_prompts = []

    if not video_prompts:
        video_prompts = [f"A continuous cinematic camera movement tracking shot showing the {data.product_name} in a {data.tone.lower()} commercial environment setting."]

    normalized = {
        'prompt_strategy': strategy,
        'campaign_title': parsed.get('campaign_title') or f'{data.product_name} {strategy} Campaign',
        'positioning_statement': parsed.get('positioning_statement') or f'{data.brand_name} helps {data.target_audience} achieve more with {data.product_name}.',
        'social_hook': parsed.get('social_hook') or _goal_based_headline(data, 'A better choice starts here.'),
        'social_caption': parsed.get('social_caption') or '',
        'social_post_short': parsed.get('social_post_short') or parsed.get('social_hook') or '',
        'sales_email_subject': parsed.get('sales_email_subject') or f'Introducing {data.product_name}',
        'sales_email_body': parsed.get('sales_email_body') or '',
        'product_description': parsed.get('product_description') or data.product_description,
        'ad_headline': parsed.get('ad_headline') or _goal_based_headline(data, f'Discover {data.product_name}'),
        'ad_subheadline': parsed.get('ad_subheadline') or f'Built for {data.campaign_goal.lower()}.',
        'ad_body': _short(parsed.get('ad_body') or f"{goal['copy_angle'].capitalize()} with a {data.tone.lower()} visual direction.", 195),
        'image_idea': image_idea,
        'image_prompt': _final_image_prompt(parsed, data, strategy),
        'image_overlay_text': overlay,
        'design_direction': design_direction,
        'color_palette': color_palette,
        
        'font_family': parsed.get('font_family') or 'modern',
        'text_alignment': parsed.get('text_alignment') or 'left',
        'headline_color': parsed.get('headline_color') or '#0f172a',
        'body_color': parsed.get('body_color') or '#334155',
        'accent_color': parsed.get('accent_color') or (color_palette[1] if len(color_palette) > 1 else '#3b82f6'),

        'video_storyboard': [str(item) for item in (parsed.get('video_storyboard') or [])][:6] or [
            f"Scene 1: Establish the audience need and the Goal: {data.campaign_goal}.",
            f"Scene 2: Reveal {data.product_name} in a {data.tone.lower()} visual style.",
            f"Scene 3: Show the key benefit: {data.key_benefits or data.product_description}.",
            f"Scene 4: End with {data.brand_name} and CTA: {cta}.",
        ],
        'video_generation_prompts': video_prompts,
        'hashtags': [str(item) for item in hashtags][:8],
        'call_to_action': cta,
        'content_calendar': [str(item) for item in (parsed.get('content_calendar') or [])][:5] or [
            f'Day 1: Goal-focused launch post: {data.campaign_goal}.',
            f'Day 2: Tone-focused creative post: {data.tone}.',
            f'Day 3: CTA reminder: {cta}.',
        ],
        'evaluation': EvaluationScores(**default_scores),
        'research_notes': ResearchNotes(
            generation_approach=(
                research.get('generation_approach', f'Structured prompting with the {strategy} marketing framework.')
                + f" Goal/Tone guardrails were applied: Goal='{data.campaign_goal}', Tone='{data.tone}'."
            ),
            persuasion_framework=research.get('persuasion_framework', strategy),
            why_this_should_work=research.get(
                'why_this_should_work',
                f"The output connects the campaign goal ({data.campaign_goal}) to the audience need and uses the tone ({data.tone}) to shape visual mood and wording.",
            ),
            testing_recommendation=research.get('testing_recommendation', 'A/B test headline, visual style, and CTA variations.'),
            risks_and_limitations=research.get('risks_and_limitations', 'AI output requires human review for accuracy, compliance, and brand fit.'),
        ),
        'improvement_tips': [str(item) for item in (parsed.get('improvement_tips') or [])][:5]
        or ['Review and refine with brand-specific facts.'],
    }
    return normalized


async def generate_campaign(data: CampaignInput, strategy: str | None = None) -> CampaignOutput:
    settings = get_settings()
    api_key = settings.gemini_api_key or os.getenv('GEMINI_API_KEY')
    selected_strategy = strategy or data.generation_strategy or 'Balanced'

    if not api_key or api_key == 'your_gemini_api_key_here':
        return await _mock_campaign(data, 'No Gemini API key found', selected_strategy)

    prompt = build_campaign_prompt(data, selected_strategy)

    try:
        client = genai.Client(api_key=api_key)
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json',
                temperature=0.72,
            ),
        )
        parsed = _extract_json(response.text)
        normalized = _normalize_campaign(parsed, data, selected_strategy)
        campaign = CampaignOutput(input=data, generated_by=settings.gemini_model, **normalized)

        assets = await asyncio.to_thread(create_creative_assets, campaign.model_dump())
        campaign.creative_assets = CreativeAssets(**assets)
        return campaign
    except Exception as exc:
        return await _mock_campaign(data, f'Gemini API fallback: {exc}', selected_strategy)


async def run_prompt_experiment(data: CampaignInput) -> CampaignExperimentOutput:
    strategies: List[str] = ['AIDA', 'PAS', 'Benefit-Focused']

    tasks = [generate_campaign(data, strategy) for strategy in strategies]
    variants = await asyncio.gather(*tasks)

    winner = max(variants, key=lambda item: item.evaluation.overall)
    metrics = {variant.prompt_strategy: variant.evaluation.overall for variant in variants}

    spread = max(metrics.values()) - min(metrics.values()) if metrics else 0
    comparison_summary = (
        f'{winner.prompt_strategy} achieved the highest AI quality score in this run. '
        f'The score difference between the strongest and weakest variant is {spread} points. '
        f"All variants used the same selected Goal='{data.campaign_goal}' and Tone='{data.tone}' so the comparison stays fair."
    )

    return CampaignExperimentOutput(
        input=data,
        variants=variants,
        winner_id=winner.id,
        winner_strategy=winner.prompt_strategy,
        comparison_summary=comparison_summary,
        methodology_note=(
            'The experiment generates the same marketing brief with three different prompt strategies. '
            'Goal and Tone stay fixed across variants, allowing the thesis to compare prompt strategy effects while controlling for visual/mood settings.'
        ),
        experiment_metrics=metrics,
    )