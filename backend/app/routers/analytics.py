from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, Call, Transcript
from app.schemas import AnalyticsOverview
from app.routers.business import get_or_create_business

router = APIRouter()

@router.get("/overview", response_model=AnalyticsOverview)
def overview(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    calls = db.query(Call).filter(Call.business_id == b.id).all()
    total = len(calls)
    active = sum(1 for c in calls if c.status == "in_progress")
    missed = sum(1 for c in calls if c.status == "missed")
    answered = sum(1 for c in calls if c.status in ("completed", "escalated"))
    durations = [c.duration_seconds for c in calls if c.duration_seconds]
    avg = (sum(durations) / len(durations)) if durations else 0.0
    # AI success: calls not escalated / total answered (simple proxy)
    escalated = sum(1 for c in calls if c.escalated)
    success = ((answered - escalated) / answered * 100) if answered else 0.0
    recent = [{"id": c.id, "customer": c.customer_name, "status": c.status, "started_at": c.started_at.isoformat()} for c in sorted(calls, key=lambda x: x.started_at, reverse=True)[:8]]
    return {
        "total_calls": total,
        "answered_calls": answered,
        "missed_calls": missed,
        "active_calls": active,
        "avg_duration": round(avg, 2),
        "ai_success_rate": round(success, 2),
        "recent_activity": recent,
    }

@router.get("/reports")
def reports(period: str = "daily", current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    calls = db.query(Call).filter(Call.business_id == b.id).all()
    return {"period": period, "total": len(calls), "calls": [{"id": c.id, "status": c.status, "duration": c.duration_seconds, "started_at": c.started_at.isoformat()} for c in calls]}