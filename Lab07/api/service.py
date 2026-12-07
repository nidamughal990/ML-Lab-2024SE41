import json
from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "saved-model" / "model.joblib"
OPTIONS_PATH = ROOT / "saved-model" / "options.json"
METRICS_PATH = ROOT / "saved-model" / "metrics.json"
SUPPORT_PATH = ROOT / "saved-model" / "model_support.json"

_model = None
_options = None
_metrics = None
_support = None

def load_assets():
    global _model, _options, _metrics, _support
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    if _options is None:
        _options = json.loads(OPTIONS_PATH.read_text(encoding="utf-8"))
    if _metrics is None:
        _metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    if _support is None:
        _support = json.loads(SUPPORT_PATH.read_text(encoding="utf-8"))
    return _model, _options, _metrics

def get_options():
    _, options, _ = load_assets()
    return options

def predict(payload):
    model, options, metrics = load_assets()
    brand = payload.brand
    model_name = payload.model
    if brand not in options["models_by_brand"]:
        raise ValueError("Please choose a brand from the available list.")
    if model_name not in options["models_by_brand"][brand]:
        raise ValueError("That model does not belong to the selected brand.")
    allowed = {
        "condition": options["conditions"],
        "fuel": options["fuel_types"],
        "registered_city": options["registered_cities"],
        "transaction_type": options["transaction_types"]
    }
    for field, choices in allowed.items():
        if getattr(payload, field) not in choices:
            raise ValueError(f"Please choose a valid {field.replace('_', ' ')}.")
    if not options["year_min"] <= payload.year <= options["year_max"]:
        raise ValueError(f"Choose a year from {options['year_min']} to {options['year_max']}.")
    km = 0.0 if payload.condition.lower() == "new" else payload.km_driven
    row = pd.DataFrame([{
        "Brand": brand,
        "Model": model_name,
        "Condition": payload.condition,
        "Fuel": payload.fuel,
        "Registered City": payload.registered_city,
        "Transaction Type": payload.transaction_type,
        "Year": payload.year,
        "KMs Driven": km
    }])
    estimate = float(model.predict(row)[0])
    # Keep the display non-negative; flag implausible extrapolations to the user.
    estimate = max(0.0, estimate)
    margin = float(metrics["absolute_error_90th_percentile_lakh"])
    lower = max(0.0, estimate - margin)
    upper = estimate + margin
    listing_count = _support.get(f"{brand}|||{model_name}", 0)
    warning = "This is a machine-learning estimate based on historical listings. Actual prices vary with variant, condition, location and market demand."
    if listing_count < 10:
        warning += " Caution: this make/model has limited examples in the training data, so its estimate may be less reliable."
    if payload.year < options["year_min"] or payload.year > options["year_max"]:
        warning += " The selected year is outside the dataset's observed range."
    return {
        "brand": brand, "model": model_name, "year": payload.year,
        "condition": payload.condition, "fuel": payload.fuel,
        "registered_city": payload.registered_city,
        "transaction_type": payload.transaction_type,
        "km_driven": km, "estimate_lakh": round(estimate, 2),
        "estimate_pkr": int(round(estimate * 100000)),
        "lower_lakh": round(lower, 2), "upper_lakh": round(upper, 2),
        "training_listing_count": listing_count,
        "warning": warning
    }
