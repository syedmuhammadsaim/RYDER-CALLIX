from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, AIConfig
from app.schemas import BusinessCreate, BusinessOut

router = APIRouter()

def get_or_create_business(db, user):
    b = db.query(Business).filter(Business.user_id == user.id).first()
    if not b:
        b = Business(user_id=user.id, name=user.full_name + " Business", description="")
        db.add(b)
        db.commit()
        db.refresh(b)
        cfg = AIConfig(business_id=b.id)
        db.add(cfg)
        db.commit()
    return b

@router.get("/", response_model=BusinessOut)
def get_business(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_or_create_business(db, current)

@router.put("/", response_model=BusinessOut)
def update_business(data: BusinessCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    b.name = data.name
    b.description = data.description or ""
    db.commit()
    db.refresh(b)
    return b