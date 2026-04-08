import os
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Agentic Web Intrusion Detection System"
    API_V1_STR: str = "/api/v1"

    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8

    SUPABASE_DB_URL: str = os.getenv("SUPABASE_DB_URL")

    @property
    def DATABASE_URL(self) -> str:
        if not self.SUPABASE_DB_URL:
            raise ValueError("SUPABASE_DB_URL environment variable is not set.")

        db_url = self.SUPABASE_DB_URL

        # Rewrite protocol for SQLAlchemy + asyncpg compatibility
        if db_url.startswith("postgresql://") and not db_url.startswith("postgresql+asyncpg://"):
            db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

        return db_url

    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    TARGET_SERVER_URL: str = "https://my-product-store-ui.onrender.com"

    BLOCK_THRESHOLD: float = 0.80
    MONITOR_THRESHOLD: float = 0.65
    AUTO_BLOCK_SCORE: float = 40.0
    AUTO_BLOCK_ATTACKS: int = 5

    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"
    }


settings = Settings()