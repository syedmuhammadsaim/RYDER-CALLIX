import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

def now():
    return datetime.datetime.utcnow()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=now)
    businesses = relationship("Business", back_populates="owner", cascade="all, delete-orphan")

class Business(Base):
    __tablename__ = "businesses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=now)
    owner = relationship("User", back_populates="businesses")
    ai_config = relationship("AIConfig", back_populates="business", uselist=False, cascade="all, delete-orphan")
    faqs = relationship("FAQ", back_populates="business", cascade="all, delete-orphan")
    calls = relationship("Call", back_populates="business", cascade="all, delete-orphan")
    escalations = relationship("Escalation", back_populates="business", cascade="all, delete-orphan")

class AIConfig(Base):
    __tablename__ = "ai_configs"
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), unique=True, nullable=False)
    personality = Column(String(100), default="Professional and friendly")
    language = Column(String(50), default="English")
    voice = Column(String(50), default="female")
    greeting = Column(Text, default="Hello! How can I help you today?")
    custom_instructions = Column(Text, default="")
    escalation_rules = Column(Text, default="Escalate if the customer is angry or requests a human.")
    business_info = Column(Text, default="")
    business = relationship("Business", back_populates="ai_config")

class FAQ(Base):
    __tablename__ = "faqs"
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=now)
    business = relationship("Business", back_populates="faqs")

class Call(Base):
    __tablename__ = "calls"
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    customer_name = Column(String(255), default="Unknown")
    customer_phone = Column(String(50), default="")
    status = Column(String(50), default="in_progress")  # in_progress, completed, missed, escalated
    started_at = Column(DateTime, default=now)
    ended_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, default=0.0)
    summary = Column(Text, default="")
    escalated = Column(Boolean, default=False)
    recording_enabled = Column(Boolean, default=False)
    business = relationship("Business", back_populates="calls")
    transcripts = relationship("Transcript", back_populates="call", cascade="all, delete-orphan", order_by="Transcript.created_at")
    escalations = relationship("Escalation", back_populates="call", cascade="all, delete-orphan")

class Transcript(Base):
    __tablename__ = "transcripts"
    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(Integer, ForeignKey("calls.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=now)
    call = relationship("Call", back_populates="transcripts")

class Escalation(Base):
    __tablename__ = "escalations"
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    call_id = Column(Integer, ForeignKey("calls.id"), nullable=True)
    summary = Column(Text, default="")
    status = Column(String(50), default="open")  # open, in_review, resolved
    customer_name = Column(String(255), default="")
    created_at = Column(DateTime, default=now)
    business = relationship("Business", back_populates="escalations")
    call = relationship("Call", back_populates="escalations")

class SettingsModel(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    notifications_email = Column(Boolean, default=True)
    notifications_calls = Column(Boolean, default=True)
    data_retention_days = Column(Integer, default=90)