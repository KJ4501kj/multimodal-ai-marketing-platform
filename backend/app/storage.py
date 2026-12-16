import json
from pathlib import Path
from typing import Any, Dict, List
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "thesis_database.db"

# SQLite setup
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class CampaignModel(Base):
    __tablename__ = "campaigns"
    id = Column(String, primary_key=True, index=True)
    created_at = Column(String)
    data = Column(Text)  # Storing as JSON text makes it easy to migrate to Supabase later

class FeedbackModel(Base):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(String, index=True)
    created_at = Column(String)
    data = Column(Text)

Base.metadata.create_all(bind=engine)

def save_campaign(campaign: Dict[str, Any]) -> Dict[str, Any]:
    db = SessionLocal()
    try:
        db_campaign = CampaignModel(
            id=campaign["id"],
            created_at=campaign["created_at"],
            data=json.dumps(campaign, ensure_ascii=False)
        )
        db.add(db_campaign)
        db.commit()
        return campaign
    finally:
        db.close()

def list_campaigns() -> List[Dict[str, Any]]:
    db = SessionLocal()
    try:
        records = db.query(CampaignModel).order_by(CampaignModel.created_at.desc()).limit(50).all()
        return [json.loads(record.data) for record in records]
    finally:
        db.close()

def save_feedback(feedback: Dict[str, Any]) -> Dict[str, Any]:
    db = SessionLocal()
    try:
        db_feedback = FeedbackModel(
            campaign_id=feedback["campaign_id"],
            created_at=feedback["created_at"],
            data=json.dumps(feedback, ensure_ascii=False)
        )
        db.add(db_feedback)
        db.commit()
        return feedback
    finally:
        db.close()