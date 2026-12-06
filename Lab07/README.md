# AutoVista Pakistan — Lab 07

A car-price estimation application based on the complete supplied Lab 06 Pakistan used-cars dataset. The saved model uses the Lab 06 multiple linear regression approach, extended to all valid listings and all available brands/models. Brand and Model are separate categorical features, so the same price is not assumed for different models.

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

Open `http://127.0.0.1:8000` in a browser. The API routes are `GET /options` (all 23 brands, 303 models and supported input choices), `GET /health` (service/model status) and `POST /predict` (price estimate). The model uses every supplied prediction input: Brand, Model, Condition (New or Used), Fuel, Registered City, Transaction Type, Manufacturing Year, and Kilometres Driven. Brand and Model are separately one-hot encoded; year and mileage also contribute through engineered numeric features. Therefore, mileage is not the only basis for the estimate. New cars are treated as 0 km; used-car mileage accepts values from 0 to 1,000,000 km. All these inputs contribute to the estimate. New cars are treated as 0 km; used-car mileage accepts values from 0 to 1,000,000 km.

## Train and test

```bash
python training/train_model.py
python -m pytest -q api/tests
```

The source listings are historical data collected around 2020. Predictions are estimates, not guaranteed or live market prices. The source has limited recent-year and premium-model examples, so accuracy for rare luxury models cannot be guaranteed. The supplied data contains all 23 brands and all 303 distinct model names. New-car mileage is automatically set to zero; used-car mileage can be entered freely within the accepted range.
