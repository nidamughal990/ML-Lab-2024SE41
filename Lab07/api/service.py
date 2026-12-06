from pathlib import Path
import json
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / 'saved-model'
_model = _metadata = _options = _metrics = _evidence = None

def load_artifacts():
    global _model, _metadata, _options, _metrics, _evidence
    if _model is None: _model = joblib.load(MODEL_DIR / 'model.joblib')
    if _metadata is None: _metadata = json.loads((MODEL_DIR / 'metadata.json').read_text(encoding='utf-8'))
    if _options is None: _options = json.loads((MODEL_DIR / 'options.json').read_text(encoding='utf-8'))
    if _metrics is None: _metrics = json.loads((MODEL_DIR / 'metrics.json').read_text(encoding='utf-8'))
    if _evidence is None: _evidence = json.loads((MODEL_DIR / 'price_evidence.json').read_text(encoding='utf-8'))
    return _model, _metadata

def get_options(): load_artifacts(); return _options
def get_metrics(): load_artifacts(); return _metrics

def predict_price(request):
    model, metadata = load_artifacts(); options = _options
    if request.brand not in options['brands']: raise ValueError('Please choose a brand from the available list.')
    if request.model not in options['models_by_brand'].get(request.brand, []): raise ValueError('Please choose a model that belongs to the selected brand.')
    if request.condition not in options['conditions'] or request.fuel not in options['fuels']: raise ValueError('Please choose valid condition and fuel options.')
    if request.city not in options['cities']: raise ValueError('Please choose a registered city from the available list.')
    if not options['year_min'] <= request.year <= options['year_max']: raise ValueError(f"Year must be between {options['year_min']} and {options['year_max']} based on the dataset.")
    km = 0 if request.condition == 'New' else request.kilometers
    row = pd.DataFrame([{'Age': options['reference_year'] - request.year, 'KM_k': km / 1000, 'Brand': request.brand, 'Model': request.model, 'Condition': request.condition, 'Fuel': request.fuel, 'Registered City': request.city}])
    regression_price = max(0.0, float(model.predict(row)[0]))
    same_model_year = [e for e in _evidence if e['brand'] == request.brand and e['model'] == request.model and e['year'] == request.year]
    city_matches = [e for e in same_model_year if e.get('city') == request.city]
    warnings = []
    price = regression_price
    city_effect = 0.0
    if same_model_year:
        total = sum(e['count'] for e in same_model_year)
        overall = sum(e['median_lakh'] * e['count'] for e in same_model_year) / total
        # Anchor rare model/year predictions to that vehicle's own supplied evidence.
        anchor_weight = 0.90 if total >= 5 else 0.98
        price = anchor_weight * overall + (1 - anchor_weight) * regression_price
        if total < 5:
            warnings.append(f'Limited evidence: only {total} supplied listing(s) match this exact brand, model and year.')
        if city_matches:
            city_count = sum(e['count'] for e in city_matches)
            city_median = sum(e['median_lakh'] * e['count'] for e in city_matches) / city_count
            # City evidence adjusts the same model/year anchor, never unrelated vehicles.
            city_weight = 0.30 if city_count >= 5 else (0.18 if city_count >= 2 else 0.08)
            before_city = price
            price = (1 - city_weight) * price + city_weight * city_median
            city_effect = price - before_city
            if city_count < 5:
                warnings.append(f'City-specific evidence for {request.city} is limited ({city_count} listing(s)); city influence is therefore kept modest.')
        else:
            warnings.append(f'No exact model/year listing was recorded for {request.city}; the selected city is still included in the trained regression model, but direct city-specific evidence is unavailable.')
    else:
        same_model = [e for e in _evidence if e['brand'] == request.brand and e['model'] == request.model]
        if same_model:
            nearest = min(same_model, key=lambda e: abs(e['year'] - request.year))
            if abs(nearest['year'] - request.year) <= 3:
                price = 0.65 * regression_price + 0.35 * nearest['median_lakh']
                warnings.append(f"No exact-year listing was found. Estimate also uses the nearest supplied model-year evidence ({nearest['year']}).")
            else:
                warnings.append('No close model-year example exists in the supplied data; treat this estimate cautiously.')
        else:
            warnings.append('No training listings exist for this exact model; treat this estimate cautiously.')
    return max(0.0, float(price)), warnings, float(city_effect)

def get_prediction_warnings(request):
    _, metadata = load_artifacts()
    key = f"{request.brand}|||{request.model}"
    count = metadata.get('brand_model_training_counts', {}).get(key, 0)
    threshold = int(metadata.get('support_warning_threshold', 10))
    if count and count < threshold:
        return [f'Limited data: {count} usable training listing(s) for this brand/model.']
    return []
