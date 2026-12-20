from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, SettingsModel
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class SettingsIn(BaseModel):
    notifications_email: Optional[bool] = None
    notifications_calls: Optional[bool] = None
    data_retention_days: Optional[int] = None

@router.get("/")
def get_settings(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(SettingsModel).filter(SettingsModel.user_id == current.id).first()
    if not s:
        s = SettingsModel(user_id=current.id)
        db.add(s)
        db.commit()
        db.refresh(s)
    return {"notifications_email": s.notifications_email, "notifications_calls": s.notifications_calls, "data_retention_days": s.data_retention_days}

@router.put("/")
def update_settings(data: SettingsIn, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(SettingsModel).filter(SettingsModel.user_id == current.id).first()
    if not s:
        s = SettingsModel(user_id=current.id)
        db.add(s)
    if data.notifications_email is not None: s.notifications_email = data.notifications_email
    if data.notifications_calls is not None: s.notifications_calls = data.notifications_calls
    if data.data_retention_days is not None: s.data_retention_days = data.data_retention_days
    db.commit()
    db.refresh(s)
    return {"notifications_email": s.notifications_email, "notifications_calls": s.notifications_calls, "data_retention_days": s.data_retention_days}

@router.delete("/account")
def delete_account(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(current)
    db.commit()
    return {"status": "deleted"}

@router.get("/export")
def export_data(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models import Business, Call
    b = db.query(Business).filter(Business.user_id == current.id).first()
    calls = []
    if b:
        calls = db.query(Call).filter(Call.business_id == b.id).all()
    return {"user": current.email, "calls": [{"id": c.id, "status": c.status, "duration": c.duration_seconds} for c in calls]}