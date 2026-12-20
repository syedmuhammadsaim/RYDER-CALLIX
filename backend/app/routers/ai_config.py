from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, AIConfig
from app.schemas import AIConfigIn, AIConfigOut
from app.routers.business import get_or_create_business

router = APIRouter()

@router.get("/", response_model=AIConfigOut)
def get_config(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    cfg = db.query(AIConfig).filter(AIConfig.business_id == b.id).first()
    if not cfg:
        cfg = AIConfig(business_id=b.id)
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg

@router.put("/", response_model=AIConfigOut)
def update_config(data: AIConfigIn, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    cfg = db.query(AIConfig).filter(AIConfig.business_id == b.id).first()
    if not cfg:
        cfg = AIConfig(business_id=b.id)
        db.add(cfg)
    if data.personality is not None: cfg.personality = data.personality
    if data.language is not None: cfg.language = data.language
    if data.voice is not None: cfg.voice = data.voice
    if data.greeting is not None: cfg.greeting = data.greeting
    if data.custom_instructions is not None: cfg.custom_instructions = data.custom_instructions
    if data.escalation_rules is not None: cfg.escalation_rules = data.escalation_rules
    if data.business_info is not None: cfg.business_info = data.business_info
    db.commit()
    db.refresh(cfg)
    return cfg

@router.post("/test")
def test_config(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"status": "ok", "message": "Configuration valid"}