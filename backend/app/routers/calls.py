from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, Call, Transcript
from app.schemas import CallCreate, CallOut, CallDetail, TranscriptOut
from app.routers.business import get_or_create_business
from datetime import datetime

router = APIRouter()

def get_business_calls(db, user):
    b = get_or_create_business(db, user)
    return b

@router.get("/", response_model=list[CallOut])
def list_calls(status: str = None, search: str = None, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    q = db.query(Call).filter(Call.business_id == b.id)
    if status:
        q = q.filter(Call.status == status)
    if search:
        q = q.filter(Call.customer_name.ilike(f"%{search}%"))
    return q.order_by(Call.started_at.desc()).all()

@router.post("/", response_model=CallOut)
def create_call(data: CallCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    c = Call(business_id=b.id, customer_name=data.customer_name or "Unknown", customer_phone=data.customer_phone or "")
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.get("/{call_id}", response_model=CallDetail)
def get_call(call_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    c = db.query(Call).filter(Call.id == call_id, Call.business_id == b.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    return c

@router.post("/{call_id}/end", response_model=CallOut)
def end_call(call_id: int, summary: str = "", current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    c = db.query(Call).filter(Call.id == call_id, Call.business_id == b.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    c.status = "completed"
    c.ended_at = datetime.utcnow()
    if c.started_at:
        c.duration_seconds = (c.ended_at - c.started_at).total_seconds()
    if summary:
        c.summary = summary
    db.commit()
    db.refresh(c)
    return c

@router.post("/{call_id}/transcript")
def add_transcript(call_id: int, role: str, text: str, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    c = db.query(Call).filter(Call.id == call_id, Call.business_id == b.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    t = Transcript(call_id=c.id, role=role, text=text)
    db.add(t)
    db.commit()
    return {"status": "ok"}

@router.post("/{call_id}/escalate")
def escalate_call(call_id: int, summary: str = "", current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models import Escalation
    b = get_or_create_business(db, current)
    c = db.query(Call).filter(Call.id == call_id, Call.business_id == b.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    c.escalated = True
    c.status = "escalated"
    esc = Escalation(business_id=b.id, call_id=c.id, summary=summary or c.summary, customer_name=c.customer_name)
    db.add(esc)
    db.commit()
    return {"status": "escalated"}