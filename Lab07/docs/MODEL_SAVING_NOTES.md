# Model Saving Notes

## Why this project uses joblib

Both Python `pickle` and `joblib` can save and reopen Python objects. `pickle` is built into Python and is useful for general Python objects. `joblib` is commonly used with scikit-learn and is efficient for objects containing NumPy arrays. This project uses `joblib` to save its fitted scikit-learn Pipeline.

## What is saved

- `saved-model/model.joblib`: the fitted preprocessing steps and Linear Regression model in one Pipeline.
- `saved-model/metadata.json`: model name/version, save date, source dataset (OLX Pakistan used-car listings collected in 2020), training method, feature names, filters and software versions.
- `saved-model/input_schema.json`: accepted fields and their ranges/choices.
- `saved-model/metrics.json`: test-set MAE, RMSE, R² and split sizes.

Only load model files from a trusted source and use compatible Python/library versions.
