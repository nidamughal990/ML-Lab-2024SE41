
# AutoVista – Pakistan Car Price Predictor

A responsive car-price estimation website based on the supplied Lab 06 cleaned dataset and Lab 07 deployment workflow. The interface has no Explore page, no brand logos, and no model photographs. It uses one local car illustration in the Welcome hero only. Brand and model choices are text-only.

## Run on Windows

1. Open Anaconda Prompt or Command Prompt.
2. Change directory to this project folder: `cd path\to\AutoVista_Pakistan_Car_Price_Predictor`
3. Create and activate an environment: `python -m venv .venv` then `.venv\Scripts\activate`
4. Install packages: `pip install -r requirements.txt`
5. Start the app: `uvicorn api.main:app --reload`
6. Open `http://127.0.0.1:8000` in your browser.

## API routes
- `GET /options` – available car brands, models and form choices
- `GET /health` – API and saved-model status
- `POST /predict` – car-price estimate

## Model and data
The saved scikit-learn Pipeline uses Multiple Linear Regression with one-hot encoding for categorical features. Features: Brand, Model, Condition, Fuel, Registered City, Transaction Type, Year and KMs Driven. Target: `Price_lakh`. The model is trained once and saved as `saved-model/model.joblib`; the API loads this saved model for predictions.

The brand dropdown shows the 18 most frequent car brands in the supplied dataset. Model names are listed as text only. New cars are automatically assigned 0 km.

## Estimate disclaimer
The displayed estimate and range are indicative and are not guaranteed sale prices. Actual prices vary by variant, condition, location, documentation, negotiation and market demand.

click Here to visit my website:[https://autovistapk.vercel.app/]
