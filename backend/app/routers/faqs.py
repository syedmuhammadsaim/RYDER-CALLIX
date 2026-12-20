from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Business, FAQ
from app.schemas import FAQIn, FAQOut
from app.routers.business import get_or_create_business

router = APIRouter()

@router.get("/", response_model=list[FAQOut])
def list_faqs(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    return db.query(FAQ).filter(FAQ.business_id == b.id).all()

@router.post("/", response_model=FAQOut)
def create_faq(data: FAQIn, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    f = FAQ(business_id=b.id, question=data.question, answer=data.answer)
    db.add(f)
    db.commit()
    db.refresh(f)
    return f

@router.delete("/{faq_id}")
def delete_faq(faq_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = get_or_create_business(db, current)
    f = db.query(FAQ).filter(FAQ.id == faq_id, FAQ.business_id == b.id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(f)
    db.commit()
    return {"status": "deleted"}