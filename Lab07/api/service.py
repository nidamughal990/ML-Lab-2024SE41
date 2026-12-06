from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / 'saved-model'
_model = _metadata = _options = _metrics = None

def load_artifacts():
    global _model, _metadata, _options, _metrics
    if _model is None: _model = joblib.load(MODEL_DIR / 'model.joblib')
    if _metadata is None: _metadata = json.loads((MODEL_DIR / 'metadata.json').read_text(encoding='utf-8'))
    if _options is None: _options = json.loads((MODEL_DIR / 'options.json').read_text(encoding='utf-8'))
    if _metrics is None: _metrics = json.loads((MODEL_DIR / 'metrics.json').read_text(encoding='utf-8'))
    return _model, _metadata

def get_options(): load_artifacts(); return _options
def get_metrics(): load_artifacts(); return _metrics

def predict_price(request):
    model, metadata = load_artifacts(); options = _options
    if request.brand not in options['brands']: raise ValueError('Please choose a brand from the available list.')
    if request.model not in options['models_by_brand'].get(request.brand, []): raise ValueError('Please choose a model that belongs to the selected brand.')
    if request.condition not in options['conditions'] or request.fuel not in options['fuels']: raise ValueError('Please choose valid condition and fuel options.')
    if request.city not in options['cities']: raise ValueError('Please choose a registered city from the available list.')
    if request.transaction_type not in options['transaction_types']: raise ValueError('Please choose a valid transaction type.')
    if not options['year_min'] <= request.year <= options['year_max']: raise ValueError(f"Year must be between {options['year_min']} and {options['year_max']} based on the dataset.")
    km = 0.0 if request.condition == 'New' else float(request.kilometers)
    age = options['reference_year'] - request.year
    log_km = float(np.log1p(km))
    row = pd.DataFrame([{
      'Year':request.year,'Log_KM':log_km,'Age_Squared':age**2,'Age_KM':age*log_km,
      'Brand':request.brand,'Model':request.model,'Condition':request.condition,
      'Fuel':request.fuel,'Registered City':request.city,'Transaction Type':request.transaction_type
    }])
    price = float(model.predict(row)[0])
    # Avoid impossible negative estimates while not applying arbitrary brand price floors.
    return max(0.0, price)
