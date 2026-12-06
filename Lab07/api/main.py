from pathlib import Path
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from api.schemas import PredictionRequest, PredictionResponse
from api.service import load_artifacts, get_options, get_metrics, predict_price

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / 'ui'
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('autovista')
@asynccontextmanager
async def lifespan(app: FastAPI):
    load_artifacts()
    yield

app = FastAPI(title='AutoVista Pakistan API', description='Lab 07 — saved Multiple Linear Regression model served through FastAPI.', version='4.0.0', lifespan=lifespan)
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

@app.post('/predict', response_model=PredictionResponse)
def predict(request: PredictionRequest):
    try:
        price = predict_price(request)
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
            note='Estimate based on the supplied Pakistan car listings. Final value can vary with inspection, exact variant and current market conditions.',
            warnings=[]
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:
        logger.exception('Prediction failed')
        raise HTTPException(status_code=500, detail='Prediction could not be completed. Please try again.')
