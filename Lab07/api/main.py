from pathlib import Path
import logging
import time
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from api.schemas import PredictionRequest
from api.service import get_options, load_assets, predict

ROOT = Path(__file__).resolve().parents[1]
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("autovista")
app = FastAPI(title="AutoVista Car Price API", version="1.0.1")

@app.middleware("http")
async def request_log(request: Request, call_next):
    started = time.perf_counter()
    try:
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        # Do not log request bodies, car details, or other user-entered values.
        logger.info("%s %s -> %s (%.1f ms)", request.method, request.url.path,
                    response.status_code, elapsed_ms)
        return response
    except Exception:
        elapsed_ms = (time.perf_counter() - started) * 1000
        logger.exception("Request failed: %s %s (%.1f ms)",
                         request.method, request.url.path, elapsed_ms)
        raise

@app.on_event("startup")
def startup():
    load_assets()

@app.get("/health")
def health():
    try:
        load_assets()
        return {"status": "ready", "model_loaded": True}
    except Exception:
        raise HTTPException(status_code=503, detail="The prediction model is not ready.")

@app.get("/options")
def options():
    return get_options()

@app.post("/predict")
def predict_price(request: PredictionRequest):
    try:
        return predict(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

@app.get("/")
def home():
    return FileResponse(ROOT / "ui" / "index.html")

app.mount("/ui", StaticFiles(directory=ROOT / "ui"), name="ui")
