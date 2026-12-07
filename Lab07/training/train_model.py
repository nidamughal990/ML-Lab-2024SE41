from pathlib import Path
import json
import pandas as pd
import numpy as np
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "pakistan_used_cars_clean.csv")
features = ["Brand", "Model", "Condition", "Fuel", "Registered City",
            "Transaction Type", "Year", "KMs Driven"]
target = "Price_lakh"
data = df[features + [target]].copy()
data["Year"] = pd.to_numeric(data["Year"], errors="coerce")
data["KMs Driven"] = pd.to_numeric(data["KMs Driven"], errors="coerce")
data[target] = pd.to_numeric(data[target], errors="coerce")
data = data.dropna(subset=features[:-1] + [target])
data.loc[data["Condition"].astype(str).str.lower().eq("new"), "KMs Driven"] = 0
cat = features[:-2]
num = ["Year", "KMs Driven"]
prep = ColumnTransformer([
    ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                      ("onehot", OneHotEncoder(handle_unknown="ignore"))]), cat),
    ("num", Pipeline([("imputer", SimpleImputer(strategy="median")),
                      ("scale", StandardScaler())]), num)
])
pipeline = Pipeline([("prepare", prep), ("regression", LinearRegression())])
X_train, X_test, y_train, y_test = train_test_split(
    data[features], data[target], test_size=0.20, random_state=42)
pipeline.fit(X_train, y_train)
pred = pipeline.predict(X_test)
metrics = {
    "evaluation": "80/20 held-out test split; random_state=42",
    "model": "Multiple Linear Regression",
    "features": features,
    "test_rows": int(len(y_test)),
    "mae_lakh": float(mean_absolute_error(y_test, pred)),
    "rmse_lakh": float(np.sqrt(mean_squared_error(y_test, pred))),
    "r2": float(r2_score(y_test, pred)),
    "absolute_error_90th_percentile_lakh": float(np.quantile(np.abs(y_test.to_numpy()-pred), .90)),
    "note": "The displayed range is an approximate historical error band, not a guaranteed market-price interval."
}
joblib.dump(pipeline, ROOT / "saved-model" / "model.joblib")
(ROOT / "saved-model" / "metrics.json").write_text(json.dumps(metrics, indent=2))
print(json.dumps(metrics, indent=2))
