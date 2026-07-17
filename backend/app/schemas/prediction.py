"""Pydantic request/response schemas.

These give you automatic validation + OpenAPI docs. The React app will
send/receive exactly these shapes, so treat this file as the contract
between frontend and backend.
"""
from pydantic import BaseModel, Field


class HouseFeatures(BaseModel):
    """Input features for a single prediction."""
    median_income: float = Field(..., gt=0, description="Median income (in 10k units)")
    house_age: float = Field(..., ge=0, description="Median house age in years")
    avg_rooms: float = Field(..., gt=0, description="Average rooms per household")
    avg_bedrooms: float = Field(..., gt=0, description="Average bedrooms per household")
    population: float = Field(..., gt=0, description="Block population")

    model_config = {
        "json_schema_extra": {
            "example": {
                "median_income": 8.3,
                "house_age": 21,
                "avg_rooms": 6.2,
                "avg_bedrooms": 1.1,
                "population": 950,
            }
        }
    }


class PredictionResponse(BaseModel):
    predicted_price: float = Field(..., description="Predicted price in USD")
    currency: str = "USD"
    model_version: str


class BatchPredictionRequest(BaseModel):
    items: list[HouseFeatures]


class BatchPredictionResponse(BaseModel):
    predictions: list[float]
    model_version: str


class MetricsResponse(BaseModel):
    r2: float
    mae: float
    rmse: float
    n_train: int
    n_test: int
    trained_at: str
    feature_names: list[str]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    version: str
