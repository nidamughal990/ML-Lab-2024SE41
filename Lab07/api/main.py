from pathlib import Path
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from api.schemas import PredictionRequest, PredictionResponse
from api.service import load_artifacts, get_options, get_metrics, predict_price, get_prediction_warnings

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / 'ui'
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('autovista')
@asynccontextmanager
async def lifespan(app: FastAPI):
    load_artifacts()
    yield

app = FastAPI(title='AutoVista Pakistan API', description='Lab 07 — saved Multiple Linear Regression model served through FastAPI.', version='3.1.0', lifespan=lifespan)
app.mount('/static', StaticFiles(directory=str(UI)), name='static')

@app.middleware('http')
async def request_log_middleware(request: Request, call_next):
    started = time.perf_counter()
    try:
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        # Log route/status/timing only; never log submitted car or personal details.
        logger.info('request method=%s path=%s status=%s duration_ms=%.1f', request.method, request.url.path, response.status_code, elapsed_ms)
        return response
    except Exception:
        elapsed_ms = (time.perf_counter() - started) * 1000
        logger.exception('request failed method=%s path=%s duration_ms=%.1f', request.method, request.url.path, elapsed_ms)
        raise

@app.get('/', include_in_schema=False)
def home():
    return FileResponse(UI / 'index.html')

@app.get('/health')
def health():
    try:
        load_artifacts()
        return {'status':'ready','model_loaded':True,'project':'AutoVista Pakistan'}
    except Exception:
        logger.exception('Health check failed')
        raise HTTPException(status_code=503, detail='Saved model is not ready.')

@app.get('/options')
def options():
    try: return get_options()
    except Exception:
        logger.exception('Options unavailable')
        raise HTTPException(status_code=503, detail='Car options are not available.')

@app.get('/stats')
def stats():
    try:
        options = get_options()
        m = get_metrics()
        return {'brands': options['brand_count'], 'models': options['model_count'], 'records': m['rows_used'], 'algorithm': m['algorithm']}
    except Exception:
        raise HTTPException(status_code=503, detail='Model statistics are not available.')

@app.get('/metrics')
def metrics():
    try: return get_metrics()
    except Exception: raise HTTPException(status_code=503, detail='Model metrics are not available.')

@app.post('/predict', response_model=PredictionResponse)
def predict(request: PredictionRequest):
    try:
        price, evidence_warnings, city_adjustment = predict_price(request)
        # Indicative range: use the larger of the model's held-out MAE or 8%
        # of the estimate as a transparent uncertainty allowance. This is a
        # guidance band, not a statistically guaranteed confidence interval.
        metrics = get_metrics()
        # A transparent indicative band: the larger of held-out MAE and 8% of
        # this estimate. This is an error-based guide, not a confidence interval.
        margin = max(float(metrics.get('mae_lakh', 0.0)), price * 0.08)
        low = max(0.0, price - margin)
        high = price + margin
        return PredictionResponse(
            predicted_price_lakh=round(price,2),
            predicted_price_pkr=int(round(price*100000)),
            price_range_low_lakh=round(low,2),
            price_range_high_lakh=round(high,2),
            price_range_low_pkr=int(round(low*100000)),
            price_range_high_pkr=int(round(high*100000)),
            city_adjustment_lakh=round(city_adjustment, 2),
            note='Educational estimate based on supplied OLX Pakistan listings collected around 2020. City is included in the trained model and city-specific listing evidence is used when available. The range is an indicative error allowance, not a guaranteed confidence interval or live 2026 market quote.',
            warnings=evidence_warnings + get_prediction_warnings(request)
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:
        logger.exception('Prediction failed')
        raise HTTPException(status_code=500, detail='Prediction could not be completed. Please try again.')
