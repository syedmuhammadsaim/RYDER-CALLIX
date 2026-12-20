from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import auth, business, ai_config, faqs, calls, analytics, escalations, settings as settings_router, voice

app = FastAPI(title="RYDER-CALLIX API", version="1.0.0")

origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(business.router, prefix="/api/business", tags=["business"])
app.include_router(ai_config.router, prefix="/api/ai-config", tags=["ai-config"])
app.include_router(faqs.router, prefix="/api/faqs", tags=["faqs"])
app.include_router(calls.router, prefix="/api/calls", tags=["calls"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(escalations.router, prefix="/api/escalations", tags=["escalations"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["settings"])
app.include_router(voice.router, prefix="/api/voice", tags=["voice"])

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "RYDER-CALLIX"}