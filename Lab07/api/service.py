from pathlib import Path
import json
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "saved-model"


def load_artifacts():
    model_path = MODEL_DIR / "model.joblib"
    metadata_path = MODEL_DIR / "metadata.json"
    if not model_path.exists() or not metadata_path.exists():
        raise FileNotFoundError(
            "Saved model files are missing. Run: python training/train_model.py"
        )
    model = joblib.load(model_path)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    return model, metadata


def make_prediction_row(model_name: str, year: int, kilometers: int, fuel: str):
    # These are the raw columns expected by the saved preprocessing Pipeline.
    return pd.DataFrame([{
        "Age": 2020 - year,
        "KM_k": kilometers / 1000,
        "CNG": 1 if fuel == "CNG" else 0,
        "Model": model_name,
    }])


def predict_price(model, metadata, model_name: str, year: int, kilometers: int, fuel: str):
    row = make_prediction_row(model_name, year, kilometers, fuel)
    return float(model.predict(row)[0])
