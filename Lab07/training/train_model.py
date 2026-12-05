from datetime import datetime, timezone
from pathlib import Path
import json
import platform

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "pakistan_used_cars_clean.csv"
MODEL_DIR = ROOT / "saved-model"
MODEL_DIR.mkdir(exist_ok=True)

# Read the cleaned dataset supplied with Lab 06.
df = pd.read_csv(DATA_PATH)

selected_models = [
    "Mehran VXR", "Alto", "Cultus VXR", "City IVTEC",
    "Civic VTi Oriel Prosmatec", "Corolla GLI"
]

# Apply the same filters used in Lab 06.
cars = df[
    df["Model"].isin(selected_models)
    & (df["Transaction Type"] == "Cash")
    & df["Year"].between(2005, 2018)
    & df["Fuel"].isin(["Petrol", "CNG"])
    & df["Price_lakh"].between(1, 40)
    & df["KMs Driven"].between(1000, 300000)
].copy()

# Reproduce Lab 06 feature engineering.
cars["KM_k"] = cars["KMs Driven"] / 1000
cars["CNG"] = (cars["Fuel"] == "CNG").astype(int)
cars["Model"] = cars["Model"].replace(
    {"Civic VTi Oriel Prosmatec": "Civic"}
)

# Save the prepared data as a project artifact, as described in Lab 07.
prepared = cars[["Model", "Year", "Age", "KMs Driven", "KM_k", "Fuel", "CNG", "Price_lakh"]].copy()
prepared.to_csv(ROOT / "data" / "prepared_used_cars.csv", index=False)

# Keep the same feature order and Alto baseline as pd.get_dummies(..., drop_first=True).
model_categories = [
    "Alto", "City IVTEC", "Civic", "Corolla GLI", "Cultus VXR", "Mehran VXR"
]
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", "passthrough", ["Age", "KM_k", "CNG"]),
        (
            "model",
            OneHotEncoder(
                categories=[model_categories],
                drop="first",
                handle_unknown="ignore",
                sparse_output=False,
            ),
            ["Model"],
        ),
    ],
    verbose_feature_names_out=False,
)

# The saved Pipeline contains both feature preparation and Linear Regression.
pipeline = Pipeline(
    steps=[
        ("preparation", preprocessor),
        ("regression", LinearRegression()),
    ]
)

X = cars[["Age", "KM_k", "CNG", "Model"]]
y = cars["Price_lakh"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

pipeline.fit(X_train, y_train)
predictions = pipeline.predict(X_test)

metrics = {
    "test_mae_lakh": round(float(mean_absolute_error(y_test, predictions)), 6),
    "test_rmse_lakh": round(float(mean_squared_error(y_test, predictions) ** 0.5), 6),
    "test_r2": round(float(r2_score(y_test, predictions)), 6),
    "test_rows": int(len(y_test)),
    "training_rows": int(len(y_train)),
}

joblib.dump(pipeline, MODEL_DIR / "model.joblib")

feature_names = pipeline.named_steps["preparation"].get_feature_names_out().tolist()
now = datetime.now(timezone.utc).isoformat(timespec="seconds")
metadata = {
    "project": "Pakistan Used Car Price Prediction",
    "source_lab": "Lab 06 - Multiple Linear Regression",
    "model_version": "1.0.0",
    "saved_at_utc": now,
    "source_dataset": "data/pakistan_used_cars_clean.csv",
    "source_dataset_origin": "OLX Pakistan used-car listings",
    "dataset_collection_year": 2020,
    "dataset_collection_date": "2020 (year supplied by the user; exact day/month not specified)",
    "training_code": "training/train_model.py",
    "algorithm": "sklearn.linear_model.LinearRegression",
    "saved_object": "scikit-learn Pipeline (feature preparation + Linear Regression)",
    "target": "Price_lakh",
    "price_unit": "PKR lakh",
    "age_reference_year": 2020,
    "baseline_model": "Alto",
    "features": feature_names,
    "supported_models": model_categories,
    "supported_fuel_types": ["Petrol", "CNG"],
    "training_filter": {
        "transaction_type": "Cash",
        "year_range": [2005, 2018],
        "price_lakh_range": [1, 40],
        "mileage_km_range": [1000, 300000],
        "fuel_types": ["Petrol", "CNG"],
    },
    "training_method": "80/20 train-test split with random_state=42",
    "software_versions": {
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "scikit_learn": sklearn.__version__,
        "joblib": joblib.__version__,
    },
    "note": "The dataset consists of used-car listings collected from OLX in 2020, as confirmed by the user. The Pipeline stores one-hot encoding and Linear Regression together. Age uses the 2020 reference year from Lab 06.",
}
(MODEL_DIR / "metadata.json").write_text(
    json.dumps(metadata, indent=2), encoding="utf-8"
)
(MODEL_DIR / "metrics.json").write_text(
    json.dumps(metrics, indent=2), encoding="utf-8"
)

schema = {
    "input_fields": {
        "model": model_categories,
        "year": {"minimum": 2005, "maximum": 2018},
        "kilometers": {"minimum": 1000, "maximum": 300000},
        "fuel": ["Petrol", "CNG"],
    },
    "derived_features": {
        "Age": "2020 - year (same reference year used in Lab 06 prediction examples)",
        "KM_k": "kilometers / 1000",
        "CNG": "1 for CNG, otherwise 0",
        "Model": "Passed to the saved Pipeline; OneHotEncoder uses Alto as the baseline",
    },
}
(MODEL_DIR / "input_schema.json").write_text(
    json.dumps(schema, indent=2), encoding="utf-8"
)

print("Pipeline saved:", MODEL_DIR / "model.joblib")
print("Prepared data saved:", ROOT / "data" / "prepared_used_cars.csv")
print("Feature columns:", feature_names)
print("Training rows:", len(X_train), "| Test rows:", len(X_test))
print("Metrics:", metrics)
