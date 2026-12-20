from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserRegister(BaseModel):
    email: EmailStr
    full_name: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime
    class Config:
        from_attributes = True

class BusinessCreate(BaseModel):
    name: str
    description: Optional[str] = ""

class BusinessOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
    class Config:
        from_attributes = True

class AIConfigIn(BaseModel):
    personality: Optional[str] = None
    language: Optional[str] = None
    voice: Optional[str] = None
    greeting: Optional[str] = None
    custom_instructions: Optional[str] = None
    escalation_rules: Optional[str] = None
    business_info: Optional[str] = None

class AIConfigOut(BaseModel):
    id: int
    business_id: int
    personality: str
    language: str
    voice: str
    greeting: str
    custom_instructions: str
    escalation_rules: str
    business_info: str
    class Config:
        from_attributes = True

class FAQIn(BaseModel):
    question: str
    answer: str

class FAQOut(BaseModel):
    id: int
    question: str
    answer: str
    class Config:
        from_attributes = True

class TranscriptOut(BaseModel):
    id: int
    role: str
    text: str
    created_at: datetime
    class Config:
        from_attributes = True

class CallCreate(BaseModel):
    customer_name: Optional[str] = "Unknown"
    customer_phone: Optional[str] = ""

class CallOut(BaseModel):
    id: int
    customer_name: str
    customer_phone: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    duration_seconds: float
    summary: str
    escalated: bool
    class Config:
        from_attributes = True

class CallDetail(CallOut):
    transcripts: List[TranscriptOut] = []

class EscalationOut(BaseModel):
    id: int
    call_id: Optional[int]
    summary: str
    status: str
    customer_name: str
    created_at: datetime
    class Config:
        from_attributes = True

class AnalyticsOverview(BaseModel):
    total_calls: int
    answered_calls: int
    missed_calls: int
    active_calls: int
    avg_duration: float
    ai_success_rate: float
    recent_activity: List[dict]