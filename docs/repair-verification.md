# Identification repair verification

Verified locally on 9 December 2026, based on integration commit `ce99e7c`.

## Problem and repair

A fresh checkout excludes the trained checkpoint, and backend dependencies omitted
the multipart parser required for photo uploads. The generic identification error
does not reveal which exception occurred on a different laptop; its terminal log
was not available for this review.

The repair adds a repeatable download with size and SHA-256 verification, a real
inference check, the upload dependency, and actionable model-load diagnostics.
It also fixes the photo-preview lint error, prevents changing the photo during a
pending prediction, cancels requests when leaving the screen, and reports when a
recognized animal cannot be saved because its encyclopedia entry is missing.

## Results

- Original external model downloaded and verified: 44,889,163 bytes; no retraining.
- Real CPU inference on `frontend/public/animals/lion.jpg`: lion, 97.65% confidence.
- 40 automated tests passed, including real-model guest and authenticated uploads,
  private history access, account features, validation and safe model installation.
- Browser flow passed: guest identification, registration, login, real identification,
  saved scan details and image, encyclopedia profile, add/remove favorite and logout.
- Unauthenticated access to the saved image returned 401.
- Desktop and 360-pixel mobile screenshots inspected; no horizontal mobile overflow
  or browser JavaScript errors in the tested flow.
- Frontend ESLint and production build passed.
- Fresh database schema, updates and seed loaded successfully with 50 species.

Test environment: macOS arm64, Python 3.13, PyTorch 2.15.0, torchvision 0.29.2,
PostgreSQL 17 and Chrome. Tests used a disposable local database and synthetic
accounts, not production credentials or user data. The test client emitted one
upstream httpx deprecation warning; no tests failed.

This is a functional smoke test, not a new model-accuracy evaluation or a guarantee
for every animal/photo/device. The colleague's laptop has not been directly tested.
Follow [setup instructions](setup.md#repair-the-identification-temporarily-unavailable-error)
on the machine running the backend, then restart it. Weights and datasets remain
outside Git; existing teammate work is preserved.

To repeat the automated checks against a disposable PostgreSQL database:

```sh
python -m pip install pytest httpx
WILDPEDIA_RUN_MODEL_SMOKE=1 WILDPEDIA_TEST_DATABASE_URL='<disposable PostgreSQL URL>' python -m pytest tests/user_features tests/model_setup -q
```
