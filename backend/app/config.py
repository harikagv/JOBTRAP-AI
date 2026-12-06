"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent  # jobtrap-ai/
BACKEND_DIR = Path(__file__).resolve().parent.parent      # jobtrap-ai/backend/


class Settings(BaseSettings):
    app_name: str = "JOBTRAP AI"
    app_tagline: str = "Detect Fake Jobs Before They Trap You."
    environment: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Security
    jwt_secret_key: str = "jobtrap-ai-dev-secret-change-in-production-9f8e7d6c5b4a"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 720

    # CORS
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Database
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "jobtrap_ai"
    allow_local_fallback: bool = True

    # ML Paths & Options
    model_dir: str = str(BACKEND_DIR / "trained_models")
    dataset_dir: str = str(BACKEND_DIR / "datasets")
    enable_sentence_transformers: bool = False
    sentence_transformer_model: str = "all-MiniLM-L6-v2"

    # Optional external company verification keys (never required)
    whois_api_key: str = ""
    clearbit_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_model_dir(self) -> Path:
        p = Path(self.model_dir)
        return p if p.is_absolute() else (BASE_DIR / p)

    @property
    def resolved_dataset_dir(self) -> Path:
        p = Path(self.dataset_dir)
        return p if p.is_absolute() else (BASE_DIR / p)

    @property
    def local_db_dir(self) -> Path:
        return BACKEND_DIR / "local_db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
