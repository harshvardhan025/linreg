"""Central application configuration.

Uses pydantic-settings so values can be overridden with environment
variables or a `.env` file without touching the code.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]  # -> backend/


class Settings(BaseSettings):
    # --- App metadata ---
    APP_NAME: str = "Linear Regression Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # --- Paths ---
    MODEL_DIR: Path = BASE_DIR / "app" / "ml" / "artifacts"
    MODEL_FILE: str = "linreg_pipeline.joblib"
    METRICS_FILE: str = "metrics.json"
    DATA_FILE: Path = BASE_DIR / "data" / "housing.csv"

    # --- CORS (so the React dev server can call the API) ---
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def model_path(self) -> Path:
        return self.MODEL_DIR / self.MODEL_FILE

    @property
    def metrics_path(self) -> Path:
        return self.MODEL_DIR / self.METRICS_FILE


@lru_cache
def get_settings() -> Settings:
    """Cached singleton so settings are parsed only once."""
    return Settings()
