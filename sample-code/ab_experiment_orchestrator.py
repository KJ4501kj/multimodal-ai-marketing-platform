"""
Sample Highlight: Concurrent A/B Prompt Strategy Experiment Runner
Source: backend/app/ai_service.py

Executes controlled marketing prompt experiments across AIDA, PAS, and
Benefit-Focused frameworks concurrently via asyncio.gather while holding
Goal and Tone fixed so strategy impact can be isolated and measured.
"""

import asyncio
from typing import Awaitable, Callable, Dict, List, Protocol


class CampaignVariant(Protocol):
    id: str
    prompt_strategy: str
    overall_score: int


async def run_controlled_ab_experiment(
    brief: Dict[str, str],
    generate_fn: Callable[[Dict[str, str], str], Awaitable[CampaignVariant]],
    strategies: List[str] | None = None,
) -> Dict[str, object]:
    """
    Runs all prompt strategies in parallel, selects the highest-scoring
    winner, and computes the inter-strategy score spread for research logging.
    """
    active_strategies = strategies or ["AIDA", "PAS", "Benefit-Focused"]

    variants = await asyncio.gather(
        *(generate_fn(brief, strategy) for strategy in active_strategies)
    )

    winner = max(variants, key=lambda item: item.overall_score)
    metrics = {variant.prompt_strategy: variant.overall_score for variant in variants}
    spread = max(metrics.values()) - min(metrics.values()) if metrics else 0

    return {
        "winner_id": winner.id,
        "winner_strategy": winner.prompt_strategy,
        "experiment_metrics": metrics,
        "score_spread": spread,
        "comparison_summary": (
            f"{winner.prompt_strategy} achieved the highest AI quality score "
            f"with a {spread}-point spread across {len(variants)} controlled variants."
        ),
        "variants": variants,
    }
