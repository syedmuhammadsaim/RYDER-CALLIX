import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "RYDER-CALLIX"
    ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production-please-use-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "sqlite:///./ryder_callix.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    GEMINI_API_KEY: str = ""
    DEEPGRAM_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()