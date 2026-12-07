"""Central configuration and logging setup for Linguistic Drift."""

from __future__ import annotations

import logging
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment or defaults."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Linguistic Drift"
    app_env: str = "development"
    log_level: str = "INFO"

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = f"sqlite:///{(PROJECT_ROOT / 'backend' / 'data' / 'linguistic_drift.db').as_posix()}"
    dataset_dir: Path = PROJECT_ROOT / "dataset"
    experiment_output_dir: Path = PROJECT_ROOT / "experiments" / "outputs"
    nltk_data_dir: Path = PROJECT_ROOT / "backend" / "data" / "nltk_data"

    mtld_ttr_threshold: float = 0.72
    mtld_min_tokens: int = 10
    log_odds_min_freq: int = 2
    log_odds_prior_weight: float = 1.0
    max_text_length: int = 50000
    random_seed: int = 42

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance and configure NLTK data path."""
    settings = Settings()
    import nltk

    nltk_path = str(settings.nltk_data_dir.resolve())
    if nltk_path not in nltk.data.path:
        nltk.data.path.insert(0, nltk_path)
    return settings


def configure_logging() -> logging.Logger:
    """Configure structured application logging."""
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return logging.getLogger("linguistic_drift")
