from pathlib import Path
import json
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / 'saved-model'
_model = None
_metadata = None
_options = None
_metrics = None

def load_artifacts():
    global _model, _metadata, _options, _metrics
    if _model is None:
        _model = joblib.load(MODEL_DIR / 'model.joblib')
    if _metadata is None:
        _metadata = json.loads((MODEL_DIR / 'metadata.json').read_text(encoding='utf-8'))
    if _options is None:
        _options = json.loads((MODEL_DIR / 'options.json').read_text(encoding='utf-8'))
    if _metrics is None:
        _metrics = json.loads((MODEL_DIR / 'metrics.json').read_text(encoding='utf-8'))
    return _model, _metadata

def get_options():
    load_artifacts()
    return _options

def get_metrics():
    load_artifacts()
    return _metrics

def predict_price(request):
    model, metadata = load_artifacts()
    options = _options
    if request.brand not in options['brands']:
        raise ValueError('Please choose a brand from the available list.')
    if request.model not in options['models_by_brand'].get(request.brand, []):
        raise ValueError('Please choose a model that belongs to the selected brand.')
    if request.condition not in options['conditions'] or request.fuel not in options['fuels']:
        raise ValueError('Please choose valid condition and fuel options.')
    if not options['year_min'] <= request.year <= options['year_max']:
        raise ValueError(f"Year must be between {options['year_min']} and {options['year_max']} based on the dataset.")
    row = pd.DataFrame([{ 
        'Age': options['reference_year'] - request.year,
        'KM_k': request.kilometers / 1000,
        'Brand': request.brand, 'Model': request.model,
        'Condition': request.condition, 'Fuel': request.fuel
    }])
    return max(0.0, float(model.predict(row)[0]))


def get_prediction_warnings(request):
    """Return evidence warnings for a selected brand/model from training data."""
    _, metadata = load_artifacts()
    key = f"{request.brand}|||{request.model}"
    count = metadata.get('brand_model_training_counts', {}).get(key, 0)
    threshold = int(metadata.get('support_warning_threshold', 10))
    if count == 0:
        return ['This brand/model has no usable training examples. The displayed value is a very rough model output and should not be relied on.']
    if count < threshold:
        return [f'Limited data: only {count} usable listing(s) for this brand/model were available to train the model. Treat this estimate with extra caution.']
    return []
