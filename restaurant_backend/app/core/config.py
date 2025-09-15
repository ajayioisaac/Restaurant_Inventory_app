import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.example.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER: str = os.getenv("SMTP_USER", "user@example.com")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "password")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "noreply@example.com")

settings = Settings()
# This class will automatically read environment variables and provide default values if they are not set.