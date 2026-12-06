# Model saving notes

- Project: AutoVista Pakistan
- Source: Lab 06 cleaned OLX Pakistan used-car dataset (2020 listings)
- Algorithm: Multiple Linear Regression (`sklearn.linear_model.LinearRegression`)
- Saver: `joblib`
- Saved artifact: `saved-model/model.joblib`
- Inputs: Age, KM_k, Brand, Model, Condition, Fuel
- Target: `Price_lakh`
- Age reference year: 2020, matching Lab 06
- Split: 80/20 with `random_state=42`
- Preprocessing: median imputation for numeric values; most-frequent imputation and one-hot encoding for categorical values
- The application loads the saved pipeline; it does not retrain for each user request.
- Load only trusted model files and keep compatible Python/library versions.
