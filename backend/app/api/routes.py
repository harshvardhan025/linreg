"""API routes — the HTTP surface your React app talks to."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.prediction import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    HouseFeatures,
    MetricsResponse,
    PredictionResponse,
)
from app.services.model_service import ModelNotLoadedError, ModelService, get_model_service

router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health(svc: ModelService = Depends(get_model_service)) -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=svc.is_loaded, version=svc.version)


@router.get("/metrics", response_model=MetricsResponse, tags=["model"])
def metrics(svc: ModelService = Depends(get_model_service)) -> MetricsResponse:
    if not svc.metrics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Metrics not available. Train the model first.",
        )
    return MetricsResponse(**svc.metrics)


@router.post("/predict", response_model=PredictionResponse, tags=["model"])
def predict(
    payload: HouseFeatures,
    svc: ModelService = Depends(get_model_service),
) -> PredictionResponse:
    try:
        price = svc.predict_one(payload.model_dump())
    except ModelNotLoadedError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    return PredictionResponse(
        predicted_price=round(price, 2), model_version=svc.version
    )


@router.post("/predict/batch", response_model=BatchPredictionResponse, tags=["model"])
def predict_batch(
    payload: BatchPredictionRequest,
    svc: ModelService = Depends(get_model_service),
) -> BatchPredictionResponse:
    try:
        rows = [item.model_dump() for item in payload.items]
        preds = svc.predict_many(rows)
    except ModelNotLoadedError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    return BatchPredictionResponse(
        predictions=[round(p, 2) for p in preds], model_version=svc.version
    )
