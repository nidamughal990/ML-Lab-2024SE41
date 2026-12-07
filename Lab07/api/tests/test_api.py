from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True

def test_options_contains_car_choices():
    data = client.get("/options").json()
    assert data["brands"]
    assert data["models_by_brand"]

def test_prediction_and_new_car_mileage_rule():
    data = client.get("/options").json()
    brand = data["brands"][0]
    model = data["models_by_brand"][brand][0]
    payload = {
        "brand": brand, "model": model, "condition": "New",
        "fuel": data["fuel_types"][0],
        "registered_city": data["registered_cities"][0],
        "transaction_type": data["transaction_types"][0],
        "year": data["year_max"], "km_driven": 90000
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    assert response.json()["km_driven"] == 0
    assert response.json()["estimate_lakh"] >= 0
    assert "training_listing_count" in response.json()
    assert response.json()["warning"]

def test_invalid_brand_model_pair():
    data = client.get("/options").json()
    payload = {
        "brand": data["brands"][0], "model": "Not a real model",
        "condition": data["conditions"][0], "fuel": data["fuel_types"][0],
        "registered_city": data["registered_cities"][0],
        "transaction_type": data["transaction_types"][0],
        "year": data["year_max"], "km_driven": 1000
    }
    assert client.post("/predict", json=payload).status_code == 422
