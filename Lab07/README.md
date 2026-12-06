# AutoVista Pakistan — Lab 07

A simple car-price estimation application based on the Lab 06 Pakistan used-cars dataset and Multiple Linear Regression model.

## Included files
- `data/pakistan_used_cars_clean.csv` — supplied cleaned dataset.
- `data/prepared_cars.csv` — cleaned and feature-engineered dataset.
- `training/train_model.py` — data preparation, model training, evaluation and saving.
- `saved-model/model.joblib` — saved preprocessing pipeline and Linear Regression model.
- `saved-model/metadata.json` — model and dataset information.
- `saved-model/input_schema.json` — accepted prediction fields.
- `saved-model/metrics.json` — evaluation results.
- `saved-model/options.json` — dataset-supported form choices.
- `api/` — FastAPI application, request schemas, prediction service and tests.
- `ui/` — HTML, CSS and JavaScript interface.
- `requirements.txt` — Python packages needed to run the project.

## Run locally
From this folder, create and activate a virtual environment, then install the packages:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

Install and start:

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000` in a browser. The API routes required for the project are `GET /options` (supported form choices), `GET /health` (service/model status) and `POST /predict` (price estimate). Request status and timing are recorded in the application log without storing submitted car details.

## Train and test

```bash
python training/train_model.py
python -m pytest -q api/tests
```

The source listings are historical data collected around 2020. Predictions are educational estimates, not guaranteed or live market prices.
