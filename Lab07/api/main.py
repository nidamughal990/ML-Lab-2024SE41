from pathlib import Path
import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import PredictionRequest, PredictionResponse
from api.service import load_artifacts, predict_price

ROOT = Path(__file__).resolve().parents[1]
UI_DIR = ROOT / "ui"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("used_car_price_api")

app = FastAPI(
    title="Pakistan Used Car Price Prediction API",
    description="A FastAPI application using the saved Lab 06 preparation and Linear Regression Pipeline.",
    version="1.0.0",
)

try:
    model, metadata = load_artifacts()
except Exception:
    logger.exception("Saved model could not be loaded during application startup")
    model, metadata = None, None

app.mount("/static", StaticFiles(directory=str(UI_DIR)), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(UI_DIR / "index.html")


@app.get("/health")
def health():
    ready = model is not None and metadata is not None
    return {"status": "ok" if ready else "degraded", "model_loaded": ready}


@app.get("/options")
def options():
    if metadata is None:
        raise HTTPException(status_code=503, detail="Model is not ready. Check the saved model files.")
    return {
        "models": metadata["supported_models"],
        "fuel_types": metadata["supported_fuel_types"],
        "year_range": [2005, 2018],
        "kilometers_range": [1000, 300000],
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    if model is None or metadata is None:
        raise HTTPException(status_code=503, detail="Saved model is not loaded.")
    try:
        price_lakh = predict_price(
            model, metadata, request.model, request.year,
            request.kilometers, request.fuel,
        )
        logger.info("Prediction completed for supported model=%s", request.model)
        return PredictionResponse(
            predicted_price_lakh=round(price_lakh, 2),
            predicted_price_pkr=round(price_lakh * 100000),
            note="Estimate from the Lab 06 model; actual market prices may differ.",
        )
    except Exception:
        logger.exception("Prediction failed for supported model=%s", request.model)
        raise HTTPException(status_code=500, detail="Prediction could not be completed. Please try again.")
