from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, Escalation
from app.schemas import EscalationOut
from app.routers.business import get_or_create_business

router = APIRouter()

@router.get("/", response_model=list[EscalationOut])
def list_escalations(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    return db.query(Escalation).filter(Escalation.business_id == b.id).order_by(Escalation.created_at.desc()).all()

@router.put("/{esc_id}/resolve")
def resolve(esc_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    e = db.query(Escalation).filter(Escalation.id == esc_id, Escalation.business_id == b.id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Not found")
    e.status = "resolved"
    db.commit()
    return {"status": "resolved"}