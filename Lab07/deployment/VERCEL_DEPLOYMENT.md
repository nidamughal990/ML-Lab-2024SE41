# Vercel deployment — AutoVista Pakistan

## GitHub repository layout

For a new repository, upload the **contents of the extracted `Lab07` folder directly into the repository root**. The root should contain `api/`, `ui/`, `data/`, `saved-model/`, `vercel.json`, and `requirements.txt`. Do not upload the ZIP file itself and do not leave an extra nested `Lab07/Lab07` folder.

## Deploy

1. Push the complete project to GitHub.
2. In Vercel, import that repository.
3. Set **Root Directory** to `.` / the repository root.
4. Keep the supplied `vercel.json`; it routes requests to `api/index.py`.
5. Deploy.

## Verify the live deployment

Open each path on the deployed domain:
- `/` — welcome page and estimator.
- `/health` — should show `status: ready` and `model_loaded: true`.
- `/options` — all dataset-backed brand/model choices, conditions and fuels.
- `/stats` — catalogue and training record counts.
- `/metrics` — held-out model metrics.
- `/docs` — interactive FastAPI documentation.

Then submit a common car and a rare brand/model combination. Confirm the estimate appears and that the rare combination shows an evidence warning. Also test invalid inputs, keyboard navigation and a phone-sized screen. A successful build alone does not prove the API works.

Keep the previous repository and deployment as a backup until every live check passes.
