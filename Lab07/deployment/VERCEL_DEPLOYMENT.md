# Deploy Lab 7 from GitHub to Vercel

This guide is for a GitHub repository that already contains other labs. Lab 7 is kept in its own folder named `Lab 7`.

## 1. Check the Lab 7 folder before uploading

Make sure these files and folders are inside `Lab 7`:

- `api/`
- `data/`
- `notebooks/`
- `saved-model/`
- `training/`
- `docs/`
- `ui/`
- `requirements.txt`
- `README.md`
- `.python-version`

Do not upload only the ZIP file. Upload the extracted Lab 7 folder and preserve its internal folder structure.

## 2. Upload Lab 7 to your existing GitHub repository

1. Open your existing Machine Learning repository on GitHub.
2. Choose **Add file → Upload files**.
3. Upload the contents of the extracted `Lab 7` folder, preserving the folders listed above.
4. Enter a commit message such as `Add Lab 7 Used Car Price Prediction`.
5. Select **Commit changes**.

The repository should have this structure:

```text
Machine-Learning/
├── Lab 6/
│   └── existing Lab 6 files
└── Lab 7/
    ├── api/
    ├── data/
    ├── notebooks/
    ├── saved-model/
    ├── training/
    ├── ui/
    ├── requirements.txt
    └── README.md
```

Keep Lab 6 and Lab 7 separate. Do not delete or replace the Lab 6 files.

## 3. Import the GitHub repository into Vercel

1. Sign in at https://vercel.com/ using **Continue with GitHub**.
2. From the Vercel dashboard, choose **Add New → Project**.
3. Find your existing Machine Learning GitHub repository and select **Import**.
4. In the project configuration, set **Root Directory** to `Lab 7` (not `./` and not the repository root).
5. If Vercel asks for a framework preset, choose **Other** unless it correctly detects the Python/FastAPI app. Do not choose a Node.js framework.
6. Keep the Python version at 3.13; `.python-version` in this folder specifies it. The exact runtime package versions are pinned in `requirements.txt` to match the saved Pipeline.
7. Leave build and output settings at their defaults unless Vercel specifically requires a change.
8. Select **Deploy**.

## 4. Test the deployed project

Replace `YOUR-VERCEL-DOMAIN` with the domain assigned by Vercel.

- `https://YOUR-VERCEL-DOMAIN/` — prediction website
- `https://YOUR-VERCEL-DOMAIN/health` — API health check
- `https://YOUR-VERCEL-DOMAIN/options` — available car models and fuel types
- `https://YOUR-VERCEL-DOMAIN/docs` — interactive API documentation

The health endpoint should return `"model_loaded": true`. The prediction form should load its choices from `/options` and submit to `/predict`.

## 5. If deployment fails

1. Open the failed deployment in Vercel and inspect **Build Logs**.
2. Check that the Vercel Root Directory is exactly `Lab 7`.
3. Check that `saved-model/model.joblib` and `saved-model/metadata.json` were uploaded to GitHub.
4. Check that `requirements.txt` is present inside `Lab 7`.
5. Use the first actual error in the build logs to guide the fix. Do not add random build commands.
6. Confirm that the Vercel project is using Python 3.13 and installs the versions listed in `requirements.txt`.

Vercel FastAPI documentation: https://vercel.com/docs/frameworks/backend/fastapi
Vercel Python runtime and supported versions: https://vercel.com/docs/functions/runtimes/python
