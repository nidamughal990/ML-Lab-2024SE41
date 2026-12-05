import joblib
from pathlib import Path
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_saved_model_is_pipeline():
    model_path = Path(__file__).resolve().parents[2] / "saved-model" / "model.joblib"
    saved_model = joblib.load(model_path)
    assert hasattr(saved_model, "named_steps")
    assert "preparation" in saved_model.named_steps
    assert "regression" in saved_model.named_steps


def test_homepage_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "Used Car Price Predictor" in response.text


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["model_loaded"] is True


def test_options():
    response = client.get("/options")
    assert response.status_code == 200
    assert "Alto" in response.json()["models"]
    assert "Petrol" in response.json()["fuel_types"]


def test_predict():
    response = client.post("/predict", json={
        "model": "Civic",
        "year": 2014,
        "kilometers": 85000,
        "fuel": "Petrol",
    })
    assert response.status_code == 200
    assert response.json()["predicted_price_pkr"] > 0
    assert response.json()["currency"] == "PKR"


def test_invalid_year_is_rejected():
    response = client.post("/predict", json={
        "model": "Civic",
        "year": 2025,
        "kilometers": 60000,
        "fuel": "Petrol",
    })
    assert response.status_code == 422
