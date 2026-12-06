# AutoVista Pakistan — Lab 07: Making a Model Usable

**AutoVista Pakistan** is a complete Lab 07 application that turns the Multiple Linear Regression model from Lab 06 into a guided website for estimating car prices.

## What is included
- A saved scikit-learn Pipeline in `saved-model/model.joblib`, stored with joblib.
- Model metadata, input schema, catalogue options and evaluation metrics.
- FastAPI backend with `GET /options`, `GET /health`, `GET /stats`, `GET /metrics` and `POST /predict`.
- Responsive HTML, CSS and JavaScript interface with a welcome page, illustrated car, structured form and result panel.
- Dataset-driven brand and model dropdowns, including all 23 brands, 303 models, five fuel types, and New/Used condition options.
- Evidence-based rare-model warnings based on the number of usable training examples.
- Privacy-conscious request logging (method, route, status and duration; no submitted details).
- Training script, supplied cleaned dataset, tests and Vercel deployment instructions.

## Dataset coverage
The source is `data/pakistan_used_cars_clean.csv`, the cleaned OLX Pakistan listings supplied for Lab 06. The original cleaned dataset contains **23 distinct brand labels and 303 distinct model labels**. All brand/model combinations in that file are placed in the dropdown catalogue. Choosing a brand filters the model list to that brand's actual dataset models.

The data is historical (2020). The application calculates `Age = 2020 - Year`, consistent with the Lab 06 reference year. The output is an educational estimate, not a live market quotation or guaranteed selling price.

## Model and preprocessing
The Lab 06 algorithm is retained: **Multiple Linear Regression**. Lab 07 expands the model input fields to cover the full cleaned dataset: `Age`, `KM_k`, `Brand`, `Model`, `Condition`, and `Fuel`. Numeric missing values are median-imputed; categorical missing values are most-frequent-imputed and categories are one-hot encoded. The preprocessing and regression estimator are saved together in one Pipeline. Evaluation uses an 80/20 split with `random_state=42`.

## Folder structure
```text
Lab07/
├── api/                 # FastAPI routes, schemas, model service and tests
├── data/                # Original cleaned dataset and catalogue
├── deployment/          # Vercel and submission instructions
├── docs/                # Lab 06 reference notebook and model notes
├── saved-model/         # model.joblib + metadata/schema/options/metrics
├── training/            # model training script
├── ui/                  # index.html, styles.css and app.js
├── requirements.txt
├── vercel.json
└── README.md
```

## Run locally
Use Python 3.13 (the version recorded in `.python-version`). From the `Lab07` folder:
```bash
python -m venv .venv
```
Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```
Install packages:
```bash
pip install -r requirements.txt
```
Train and save the model:
```bash
python training/train_model.py
```
Run the app:
```bash
uvicorn api.main:app --reload
```
Open `http://127.0.0.1:8000`. FastAPI documentation: `http://127.0.0.1:8000/docs`.

Run tests:
```bash
python -m pytest -q api/tests
```

## Deployment
See `deployment/VERCEL_DEPLOYMENT.md`. For a new repository, place the contents of the extracted `Lab07` folder directly in the repository root and set Vercel Root Directory to `.`. The project includes `vercel.json` and the Python entry point `api/index.py`. See `deployment/VERCEL_DEPLOYMENT.md` for the exact layout and live verification steps.

## Limitations
- Source listings are from 2020, so estimates do not represent today's live market.
- Sparse categories may have less reliable predictions.
- The website explains this limitation beside the prediction and displays an additional caution when the selected brand/model has fewer than 10 usable training examples, or none.

## Current local evaluation
The saved full-catalogue run used 20,484 rows (16,387 training / 4,097 test). Its held-out metrics are MAE **2.7507 lakh**, RMSE **8.9390 lakh**, and R² **0.4484**. The expanded catalogue includes rare and highly varied vehicle listings, so its accuracy is lower than a model restricted to a small set of common cars. Keep this limitation visible when presenting estimates.
