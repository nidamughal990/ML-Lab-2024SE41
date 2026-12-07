# AutoVista – Pakistan Car Price Predictor

A responsive car-price estimation website built around the supplied Lab 06 cleaned dataset and the Lab 07 deployment workflow.

## Run on Windows

1. Open Anaconda Prompt or Command Prompt.
2. Change directory to this project folder:
   `cd path\to\AutoVista_Pakistan_Car_Price_Predictor`
3. Create and activate an environment:
   `python -m venv .venv`
   `.venv\Scripts\activate`
4. Install packages:
   `pip install -r requirements.txt`
5. Start the website and API:
   `uvicorn api.main:app --reload`
6. Open `http://127.0.0.1:8000` in your browser.

## Test the API

Run `pytest` from the project folder.

API routes:
- `GET /options` – available brands, models and form choices
- `GET /health` – API and saved-model status
- `POST /predict` – car-price estimate

## Model and data

The saved model is a scikit-learn Pipeline using Multiple Linear Regression and one-hot encoding for categorical features. It follows the method taught in Lab 06 and uses the relevant fields available in the supplied cleaned CSV: Brand, Model, Condition, Fuel, Registered City, Transaction Type, Year and KMs Driven. The target is `Price_lakh`.

The model is trained once and saved as `saved-model/model.joblib`. The API loads this saved model; it does not retrain for every estimate. To reproduce training, run `python training/train_model.py`.

## Images and estimates

The hero uses a realistic automotive photograph. Vehicle gallery photos are requested by make and model from an external image service; they are illustrative search results and may not show the exact trim or year. An internet connection is required for those photos. The app includes a local fallback graphic if an image cannot load.

The API logs request method, route, status and duration only; it does not log submitted car details. Rare make/model combinations receive an additional caution. The estimate and displayed range are based on historical listing data and held-out model errors. They are not guaranteed sale prices or a promise of 100% accuracy. Actual values can vary with variant, condition, inspection, documentation, negotiation and market demand.
