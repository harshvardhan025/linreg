"""Model service — loads the artifact once and serves predictions.

This is the single point of contact between the web layer (FastAPI
routes) and the ML artifact. Keeping it isolated means you can swap the
underlying model (Ridge, Lasso, a different framework) without touching
the API code.
"""
from __future__ import annotations

import json
import threading

import joblib
import pandas as pd

from app.core.config import get_settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class ModelNotLoadedError(RuntimeError):
    """Raised when a prediction is requested before the model is available."""


class ModelService:
    """Thread-safe lazy loader + predictor (singleton via get_model_service)."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._pipeline = None
        self._metrics: dict | None = None
        self._lock = threading.Lock()

    # --- loading -----------------------------------------------------------
    def load(self) -> None:
        with self._lock:
            if not self._settings.model_path.exists():
                logger.error("Model artifact missing at %s", self._settings.model_path)
                return
            self._pipeline = joblib.load(self._settings.model_path)
            if self._settings.metrics_path.exists():
                self._metrics = json.loads(self._settings.metrics_path.read_text())
            logger.info("Model loaded from %s", self._settings.model_path)

    @property
    def is_loaded(self) -> bool:
        return self._pipeline is not None

    @property
    def version(self) -> str:
        return self._settings.APP_VERSION

    @property
    def metrics(self) -> dict | None:
        return self._metrics

    # --- inference ---------------------------------------------------------
    def _ensure_loaded(self) -> None:
        if self._pipeline is None:
            self.load()
        if self._pipeline is None:
            raise ModelNotLoadedError(
                "Model artifact not found. Run `python -m app.ml.train` first."
            )

    def predict_one(self, features: dict) -> float:
        self._ensure_loaded()
        frame = pd.DataFrame([features])
        return float(self._pipeline.predict(frame)[0])

    def predict_many(self, rows: list[dict]) -> list[float]:
        self._ensure_loaded()
        frame = pd.DataFrame(rows)
        return [float(v) for v in self._pipeline.predict(frame)]


_service: ModelService | None = None


def get_model_service() -> ModelService:
    """FastAPI dependency — returns a shared ModelService instance."""
    global _service
    if _service is None:
        _service = ModelService()
        _service.load()
    return _service
