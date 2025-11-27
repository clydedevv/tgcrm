import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    TELEGRAM_BOT_TOKEN: str = ""
    DATABASE_URL: str = "sqlite:///./db.sqlite3"
    ENABLE_AI_ENRICHMENT: bool = False
    AI_PROVIDER: str = "openai"  # "anthropic" or "openai"
    AI_MODEL: str = "gpt-4o"     # e.g. "gpt-4o", "claude-3-5-sonnet-20240620"
    AI_API_KEY: str = ""
    
    # Docker/Deployment specific
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()

