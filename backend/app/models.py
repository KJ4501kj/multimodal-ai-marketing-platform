from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class CampaignInput(BaseModel):
    brand_name: str = Field(..., min_length=2, max_length=80)
    product_name: str = Field(..., min_length=2, max_length=100)
    product_description: str = Field(..., min_length=10, max_length=1200)
    target_audience: str = Field(..., min_length=3, max_length=300)
    campaign_goal: str = Field(default='Increase sales', max_length=120)
    tone: str = Field(default='Friendly and professional', max_length=100)
    platform: str = Field(default='Instagram', max_length=80)
    language: str = Field(default='English', max_length=50)
    special_offer: Optional[str] = Field(default='', max_length=250)
    key_benefits: Optional[str] = Field(default='', max_length=500)
    desired_visual_style: Optional[str] = Field(default='', max_length=250)
    competitor_or_reference: Optional[str] = Field(default='', max_length=250)
    generation_strategy: str = Field(default='Balanced', max_length=80)
    
    # Advanced Video Controls - Extended to 60 seconds
    video_duration: int = Field(default=8, ge=2, le=60, description="Target video length in seconds")
    video_fps: int = Field(default=12, ge=8, le=24, description="Frames per second")


class EvaluationScores(BaseModel):
    relevance: int = Field(..., ge=0, le=100)
    creativity: int = Field(..., ge=0, le=100)
    clarity: int = Field(..., ge=0, le=100)
    brand_fit: int = Field(..., ge=0, le=100)
    conversion_potential: int = Field(..., ge=0, le=100)
    ethical_safety: int = Field(..., ge=0, le=100)
    overall: int = Field(..., ge=0, le=100)


class ResearchNotes(BaseModel):
    generation_approach: str
    persuasion_framework: str
    why_this_should_work: str
    testing_recommendation: str
    risks_and_limitations: str


class CreativeAssets(BaseModel):
    square_ad_url: Optional[str] = None
    portrait_post_url: Optional[str] = None
    video_url: Optional[str] = None


class CampaignOutput(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    input: CampaignInput
    prompt_strategy: str = 'Balanced'
    campaign_title: str
    positioning_statement: str
    social_hook: str
    social_caption: str
    social_post_short: str
    sales_email_subject: str
    sales_email_body: str
    product_description: str
    ad_headline: str
    ad_subheadline: str
    ad_body: str
    image_idea: str
    image_prompt: str
    image_overlay_text: List[str]
    design_direction: str
    color_palette: List[str]
    
    # AI Art Direction Fields
    font_family: str = 'modern'
    text_alignment: str = 'left'
    headline_color: str = '#0f172a'
    body_color: str = '#334155'
    accent_color: str = '#3b82f6'

    video_storyboard: List[str]
    video_generation_prompts: List[str] = Field(default_factory=list, description="Optimized sequential multi-scene prompts for local AI video pipeline")
    hashtags: List[str]
    call_to_action: str
    content_calendar: List[str]
    evaluation: EvaluationScores
    research_notes: ResearchNotes
    improvement_tips: List[str]
    creative_assets: CreativeAssets = Field(default_factory=CreativeAssets)
    generated_by: str = 'gemini'
    generation_time_ms: Optional[int] = None
    note: Optional[str] = None


class CampaignExperimentOutput(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    input: CampaignInput
    variants: List[CampaignOutput]
    winner_id: str
    winner_strategy: str
    comparison_summary: str
    methodology_note: str
    experiment_metrics: Dict[str, int]


class SaveCampaignRequest(BaseModel):
    campaign: CampaignOutput


class FeedbackRequest(BaseModel):
    campaign_id: str
    user_rating: int = Field(..., ge=1, le=5)
    feedback_text: Optional[str] = Field(default='', max_length=1000)
    prompt_strategy: Optional[str] = Field(default='', max_length=80)