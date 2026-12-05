# Local Testing

1. Activate `.venv`.
2. Run `uvicorn api.main:app --reload`.
3. Open `http://127.0.0.1:8000`.
4. Try the default sample: Civic, 2014, 85,000 km, Petrol.
5. Open `http://127.0.0.1:8000/health` and confirm `model_loaded` is true.
6. Open `http://127.0.0.1:8000/docs` to inspect the API.

7. Run `python -m pytest -q api/tests`; all tests should pass.
