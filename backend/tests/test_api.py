"""Basic API tests. Run with:  pytest

These assume the model has been trained (python -m app.ml.train).
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_predict():
    payload = {
        "median_income": 8.3,
        "house_age": 21,
        "avg_rooms": 6.2,
        "avg_bedrooms": 1.1,
        "population": 950,
    }
    resp = client.post("/api/v1/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert "predicted_price" in body
    assert isinstance(body["predicted_price"], (int, float))


def test_predict_validation_error():
    # median_income must be > 0 -> should fail validation
    payload = {
        "median_income": -1,
        "house_age": 21,
        "avg_rooms": 6.2,
        "avg_bedrooms": 1.1,
        "population": 950,
    }
    resp = client.post("/api/v1/predict", json=payload)
    assert resp.status_code == 422
