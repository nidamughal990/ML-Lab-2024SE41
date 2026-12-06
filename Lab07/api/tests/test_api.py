from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_home_and_css():
    page = client.get('/')
    assert page.status_code == 200
    assert 'WELCOME TO' in page.text.upper() and 'AUTOVISTA PAKISTAN' in page.text.upper()
    assert client.get('/static/styles.css').status_code == 200
    assert client.get('/static/app.js').status_code == 200

def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['model_loaded'] is True

def test_all_dataset_brands_and_models():
    options = client.get('/options').json()
    assert len(options['brands']) == 23
    assert len(options['models']) == 303
    assert set(options['conditions']) == {'New','Used'}
    assert len(options['brand_models']) == 23
    assert set(options['fuel_types']) == {'Petrol','CNG','Hybrid','Diesel','LPG'}
    import pandas as pd
    from pathlib import Path
    raw = pd.read_csv(Path(__file__).resolve().parents[2] / 'data' / 'pakistan_used_cars_clean.csv')
    expected_brands = set(raw['Brand'].dropna().astype(str).str.strip())
    paired = raw.dropna(subset=['Brand','Model'])
    expected_pairs = set(zip(paired['Brand'].astype(str).str.strip(), paired['Model'].astype(str).str.strip()))
    actual_pairs = {(brand, model) for brand, models in options['brand_models'].items() for model in models}
    assert set(options['brands']) == expected_brands
    assert actual_pairs == expected_pairs

def test_stats():
    data = client.get('/stats').json()
    assert data['brands'] == 23 and data['models'] == 303

def test_prediction():
    options = client.get('/options').json()
    brand = 'Toyota'
    model = options['brand_models'][brand][0]
    response = client.post('/predict', json={
        'brand':brand,'model':model,'condition':'Used','fuel':'Petrol','city':'Karachi','year':2015,'kilometers':75000
    })
    assert response.status_code == 200
    assert response.json()['predicted_price_lakh'] >= 0

def test_invalid_brand_model_pair():
    response = client.post('/predict', json={
        'brand':'Toyota','model':'Civic VTi','condition':'Used','fuel':'Petrol','city':'Karachi','year':2015,'kilometers':75000
    })
    assert response.status_code == 422

def test_invalid_condition():
    response = client.post('/predict', json={
        'brand':'Toyota','model':'Corolla GLI','condition':'Old','fuel':'Petrol','city':'Karachi','year':2015,'kilometers':75000
    })
    assert response.status_code == 422


def test_docs_and_metrics_routes():
    assert client.get('/docs').status_code == 200
    metrics = client.get('/metrics')
    assert metrics.status_code == 200
    assert metrics.json()['algorithm'] == 'Multiple Linear Regression'

def test_prediction_returns_warning_field():
    options = client.get('/options').json()
    from api.service import load_artifacts
    _, metadata = load_artifacts()
    rare_key = next((key for key, count in metadata['brand_model_training_counts'].items() if count < metadata['support_warning_threshold']), None)
    assert rare_key is not None
    brand, model = rare_key.split('|||', 1)
    response = client.post('/predict', json={
        'brand':brand,'model':model,'condition':'Used','fuel':'Petrol','city':'Karachi','year':2015,'kilometers':75000
    })
    assert response.status_code == 200
    assert response.json()['warnings']

def test_invalid_fuel_is_rejected():
    response = client.post('/predict', json={
        'brand':'Toyota','model':'Corolla GLI','condition':'Used','fuel':'Electric','city':'Karachi','year':2015,'kilometers':75000
    })
    assert response.status_code == 422

def test_invalid_year_and_kilometers_are_rejected():
    base = {'brand':'Toyota','model':'Corolla GLI','condition':'Used','fuel':'Petrol','city':'Karachi','year':2015,'kilometers':75000}
    bad_year = {**base, 'year':2025}
    bad_km = {**base, 'kilometers':-1}
    assert client.post('/predict', json=bad_year).status_code == 422
    assert client.post('/predict', json=bad_km).status_code == 422


def test_input_schema_matches_api_request_fields():
    import json
    from pathlib import Path
    schema = json.loads((Path(__file__).resolve().parents[2] / 'saved-model' / 'input_schema.json').read_text())
    assert schema['required'] == ['brand','model','condition','fuel','city','year','kilometers']


def test_city_is_required_and_returned_in_prediction():
    payload = {'brand':'BMW','model':'7 Series','condition':'Used','fuel':'Petrol','city':'Karachi','year':2018,'kilometers':500}
    response = client.post('/predict', json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result['price_range_low_lakh'] <= result['predicted_price_lakh'] <= result['price_range_high_lakh']
    assert 'city' in result['note'].lower()
    assert isinstance(result['city_adjustment_lakh'], (int, float))
    assert client.post('/predict', json={k:v for k,v in payload.items() if k != 'city'}).status_code == 422

def test_new_condition_forces_zero_mileage():
    payload = {'brand':'BMW','model':'7 Series','condition':'New','fuel':'Petrol','city':'Karachi','year':2018,'kilometers':500}
    from api.schemas import PredictionRequest
    request = PredictionRequest(**payload)
    assert request.kilometers == 0
