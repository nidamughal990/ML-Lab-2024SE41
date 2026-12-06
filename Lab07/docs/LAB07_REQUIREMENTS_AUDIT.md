# Lab 07 requirements audit — AutoVista Pakistan

Compared with the supplied 38-slide presentation, **“From Trained Model to Real Use”**, and the Lab 06 notebook/data supplied for this project.

| Lab 07 topic / slide range | Project implementation | Status / note |
|---|---|---|
| Overview, slides 1–6 | Cleaned source dataset, training script, saved pipeline, API and web UI | Implemented |
| Save/reuse model, slides 7–10 | `saved-model/model.joblib`; API loads the saved artifact at startup; it does not retrain per prediction | Implemented |
| joblib vs pickle, slides 11–12 | `joblib.dump` in training and `joblib.load` in service | Implemented; joblib selected for the scikit-learn pipeline |
| Model notes, slides 13–15 | `metadata.json`, `input_schema.json`, `metrics.json`, `options.json`, README and software/code versions | Implemented |
| API purpose and GET/POST, slides 16–19 | FastAPI `GET /options`, `GET /health`, `POST /predict` | Implemented; `/stats`, `/metrics` are additional support routes |
| FastAPI, schemas, structure, slides 20–24 | `api/main.py`, `api/schemas.py`, `api/service.py`, tests; Pydantic validation and JSON response | Implemented |
| Health, logs and checks, slides 25–26 | Health endpoint, request method/path/status/duration logs, valid/invalid API tests | Implemented; logs intentionally exclude submitted details |
| Why a UI, slides 27–30 | Guided car form and readable estimate/caution panel | Implemented |
| UI technology and files, slides 31–34 | `ui/index.html`, `ui/styles.css`, `ui/app.js`; choices load from `/options`; form submits to `/predict` | Implemented |
| Usability, slides 35–36 | Responsive layout, labels/units, keyboard focus, progress and helpful errors; rare-data caution | Implemented |
| Wrap-up and further reading, slides 37–38 | Workflow notes and links in teacher reference slides | Included |
| Deployment and verification | Vercel config, Python entry point, deployment guide and live verification checklist | Deployment-ready files included; **live deployment still needs to be performed and verified** |

## Dataset coverage requested for this project

The complete supplied cleaned CSV is included. The options catalogue is generated from its original brand/model combinations and categories: 23 distinct brands, 303 distinct model labels, 5 fuel categories (Petrol, CNG, Hybrid, Diesel, LPG), and both conditions (New, Used). The form filters models by the selected brand. Automated tests compare the complete brand/model pair catalogue against the CSV.

## Relationship to Lab 06

The project retains the Lab 06 **Multiple Linear Regression** approach and its 2020 age reference year. To satisfy the explicit requirement to offer the complete dataset catalogue rather than only the six-car exercise subset, the training script retrains a preprocessing + regression Pipeline on all usable rows and uses `Age`, `KM_k`, `Brand`, `Model`, `Condition`, and `Fuel`. This is a deliberate expansion of the Lab 06 exercise, not a claim that the exact six-car fitted model was reused.

## Evaluation and limitations

The reproducible 80/20 split (`random_state=42`) used 20,484 usable rows: 16,387 training and 4,097 test rows. Held-out results: MAE 2.7507 lakh, RMSE 8.9390 lakh, R² 0.4484. Listings are historical 2020 data; predictions are educational estimates, not current market valuations. Sparse brand/model pairs display a warning based on training-split support counts.

## Final verification status

- Automated API suite: see `api/tests/test_api.py`; run `python -m pytest -q api/tests`.
- Local browser testing should include desktop, phone-size and keyboard-only interaction.
- Vercel deployment and live endpoint checks are not claimed complete until the user deploys and verifies them.
