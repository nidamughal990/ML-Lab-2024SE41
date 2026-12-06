# Lab 07 — teacher workflow reference

This implementation follows the supplied 38-slide “From Trained Model to Real Use” Lab 07 presentation.

1. **Overview:** move from cleaned listings and a trained model to a product a person can use.
2. **Save the model:** train once, save the fitted preparation + regression Pipeline with joblib, and load it when the API starts.
3. **Build the API:** FastAPI receives and validates JSON requests. The named routes include `GET /options`, `GET /health`, and `POST /predict`; `/docs` is generated automatically.
4. **Build the user interface:** HTML provides the page and fields, CSS controls the layout and colors, and JavaScript loads choices and sends requests.
5. **Connect the flow:** the page loads supported choices from `/options`; the API checks the submitted details, asks the saved model for an estimate, and returns a clear result or error.
6. **Make it usable:** the form has clear labels and units, responsive phone layout, keyboard-friendly controls, validation, progress feedback, privacy-conscious request logs, and evidence-based warnings for rare or unsupported brand/model pairs.
7. **Deploy and verify:** deploy the application and saved model, then test the homepage, health check, options, metrics, API docs, valid and invalid requests, rare-model warnings, and phone layout.

## Tool roles from the supplied presentation
- pandas and NumPy: read, clean and prepare the data.
- scikit-learn: preprocessing Pipeline and Multiple Linear Regression.
- joblib: save and reopen the fitted Pipeline.
- FastAPI: validate requests and provide API routes.
- HTML, CSS and JavaScript: create the user-facing website.

The original supplied Lab 06 notebook is retained under `notebooks/` as a reference. The model in this Lab 07 folder is retrained for the expanded all-brand/all-model application, while retaining the Lab 06 Multiple Linear Regression approach and 2020 age reference year.
