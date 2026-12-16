from datetime import datetime
from pathlib import Path
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.ai_service import generate_campaign, run_prompt_experiment
from app.config import get_settings
from app.models import CampaignInput, FeedbackRequest, SaveCampaignRequest
from app.storage import list_campaigns, save_campaign, save_feedback

# Setup basic logging to see errors in the terminal
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
app = FastAPI(
    title='AI Marketing Thesis API',
    description='Backend for AI-based generation of marketing and sales content packages.',
    version='3.0.0',
)

# Global Exception Middleware to prevent server drops on unhandled crashes
@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception as exc:
        logger.error(f"Unhandled server error: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": f"Internal Server Error: {str(exc)}"},
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "*",
                "Access-Control-Allow-Headers": "*",
            }
        )

# Relaxed CORS configuration for local testing and debugging
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from any origin (including port 3000)
    allow_credentials=False,  # Must be False when allow_origins=["*"]
    allow_methods=['*'],
    allow_headers=['*'],
)

generated_dir = Path(__file__).resolve().parent.parent / 'generated_assets'
generated_dir.mkdir(parents=True, exist_ok=True)
app.mount('/generated', StaticFiles(directory=str(generated_dir)), name='generated')


@app.get('/')
async def root():
    return {
        'message': 'AI Marketing Thesis API is running',
        'docs': '/docs',
        'health': '/health',
        'generated_assets': '/generated',
    }


@app.get('/health')
async def health_check():
    return {
        'status': 'ok',
        'environment': settings.app_env,
        'model': settings.gemini_model,
        'time': datetime.utcnow().isoformat(),
    }


@app.post('/api/generate-campaign')
async def create_campaign(payload: CampaignInput):
    campaign = await generate_campaign(payload)
    return campaign.model_dump()


@app.post('/api/generate-experiment')
async def create_prompt_experiment(payload: CampaignInput):
    experiment = await run_prompt_experiment(payload)
    return experiment.model_dump()


@app.post('/api/save-campaign')
async def save_generated_campaign(payload: SaveCampaignRequest):
    return save_campaign(payload.campaign.model_dump())


@app.get('/api/campaigns')
async def get_campaigns():
    return {'campaigns': list_campaigns()}


@app.post('/api/feedback')
async def submit_feedback(payload: FeedbackRequest):
    feedback = payload.model_dump()
    feedback['created_at'] = datetime.utcnow().isoformat()
    return save_feedback(feedback)