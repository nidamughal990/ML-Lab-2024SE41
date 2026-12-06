# Final test checklist

## Dataset and form
- [ ] All 23 brands appear from the supplied dataset.
- [ ] Every brand displays exactly its associated dataset models (303 distinct model labels overall).
- [ ] All five fuel types appear: Petrol, CNG, Hybrid, Diesel and LPG.
- [ ] New and Used condition options work.
- [ ] Year and kilometre limits are validated.
- [ ] No owner/personal details or login are requested.

## Prediction and API
- [ ] A common brand/model returns an estimate in PKR lakh and PKR.
- [ ] A rare brand/model displays an evidence-based caution.
- [ ] Invalid brand/model, fuel, condition, year and mileage are rejected helpfully.
- [ ] `/health`, `/options`, `/stats`, `/metrics` and `/docs` work.
- [ ] Request logs include route/status/timing but no submitted details.

## User experience and deployment
- [ ] Progress and error messages are understandable.
- [ ] Keyboard focus and labels are accessible.
- [ ] Layout works on desktop and mobile.
- [ ] Reset starts a fresh estimate.
- [ ] Live Vercel deployment passes the same checks.
