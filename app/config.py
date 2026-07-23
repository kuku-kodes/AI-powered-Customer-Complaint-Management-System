from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "AIVOA Co-Pilot - Complaint Logging System"
    DATABASE_URL: str = "sqlite+aiosqlite:///./aivoa_complaints.db"
    GROQ_API_KEY: Optional[str]
    GROQ_MODEL: str = "gemma2-9b-it"
    GROQ_ALTERNATE_MODEL: str = "llama-3.3-70b-versatile"
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {"pdf", "docx", "txt", "eml"}

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()