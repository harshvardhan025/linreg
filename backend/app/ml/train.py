"""Model training script.

Run this once (or on a schedule / CI job) to produce the serialized
pipeline that the API loads at runtime:

    python -m app.ml.train

Design choices that make it "industry ready":
  * Everything lives inside a single sklearn Pipeline (scaler + model) so
    the exact same preprocessing is applied at train and inference time —
    no train/serve skew.
  * Metrics are persisted alongside the model artifact.
  * The dataset is generated if missing, so the repo runs out-of-the-box;
    swap `load_dataset()` with your real data loader.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib

from app.core.config import get_settings
from app.core.logging_config import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

FEATURE_NAMES = ["median_income", "house_age", "avg_rooms", "avg_bedrooms", "population"]
TARGET = "price"


def load_dataset() -> pd.DataFrame:
    """Load CSV if present, otherwise synthesize a realistic dataset.

    Replace the synthetic branch with your production data source
    (database, warehouse, feature store, etc.).
    """
    settings = get_settings()
    if settings.DATA_FILE.exists():
        logger.info("Loading dataset from %s", settings.DATA_FILE)
        return pd.read_csv(settings.DATA_FILE)

    logger.warning("No dataset found — generating a synthetic one for demo purposes.")
    rng = np.random.default_rng(42)
    n = 2000
    median_income = rng.uniform(1, 15, n)
    house_age = rng.uniform(1, 45, n)
    avg_rooms = rng.uniform(3, 9, n)
    avg_bedrooms = rng.uniform(0.8, 2.0, n)
    population = rng.uniform(200, 4000, n)

    # A "true" relationship + noise so Linear Regression has signal to learn.
    price = (
        45_000
        + 38_000 * median_income
        - 900 * house_age
        + 15_000 * avg_rooms
        - 22_000 * avg_bedrooms
        + 5 * population
        + rng.normal(0, 25_000, n)
    )
    df = pd.DataFrame(
        {
            "median_income": median_income,
            "house_age": house_age,
            "avg_rooms": avg_rooms,
            "avg_bedrooms": avg_bedrooms,
            "population": population,
            "price": price,
        }
    )
    settings.DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.DATA_FILE, index=False)
    logger.info("Synthetic dataset saved to %s", settings.DATA_FILE)
    return df


def build_pipeline() -> Pipeline:
    """Scaler + LinearRegression bundled together."""
    return Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("model", LinearRegression()),
        ]
    )


def train() -> None:
    settings = get_settings()
    df = load_dataset()

    X = df[FEATURE_NAMES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    metrics = {
        "r2": round(float(r2_score(y_test, preds)), 4),
        "mae": round(float(mean_absolute_error(y_test, preds)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, preds))), 2),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "feature_names": FEATURE_NAMES,
    }

    settings.MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, settings.model_path)
    settings.metrics_path.write_text(json.dumps(metrics, indent=2))

    logger.info("Model saved -> %s", settings.model_path)
    logger.info("Metrics: R2=%.4f  MAE=%.2f  RMSE=%.2f",
                metrics["r2"], metrics["mae"], metrics["rmse"])


if __name__ == "__main__":
    train()
