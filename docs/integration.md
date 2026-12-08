# Integration notes (Student 4)

Integrates the existing modules according to the SDD. No database, dataset, schema or
model change was made; the five existing tables are used as they are.

## Identification API (SDD 5.2, 7.5, Fig 5-2)

`POST /api/identify`, multipart field `file`, optional `Authorization: Bearer` token.

| Case | Result |
| --- | --- |
| Valid JPEG/PNG, recognized | 200: `animal`, `confidence` (percent), `recognized`, `status`, `species` (full record incl. safety text), `message` |
| Below the threshold | 200 with `recognized: false`, `species: null` (a valid result, not an error) |
| Logged in | Image stored in `PRIVATE_UPLOAD_DIR` under a UUID name, row added to `scan_history`, `scan_id` returned. Low-confidence scans are stored with no species |
| Guest | Nothing stored |
| Saving fails | 200 with the result plus `save_warning`; the image file is removed and the transaction rolled back |
| Empty / corrupt / oversized / other format | 400 / 400 / 413 / 415 (WEBP and GIF are rejected, as the SDD allows JPEG and PNG only) |
| Invalid token | 401 |
| PyTorch, model file or inference unavailable | 503 for this endpoint only |

The model reports confidence as a percentage; it is divided by 100 before it is stored, as
`scan_history.confidence` is constrained to 0-1. The threshold comes from
`CONFIDENCE_THRESHOLD` (default 0.60).

## Files changed

- `backend/classification/router.py`: rewritten as above. PyTorch is imported on first use,
  so a missing install or checkpoint cannot stop the rest of the API from starting.
- `backend/main.py`: `/api/identify` responses added to the no-store list.
- `backend/requirements.txt`: `torch`, `torchvision`. `backend/.env.example`: `CONFIDENCE_THRESHOLD`.
- `frontend/src/api.js`: no forced JSON header for `FormData` uploads.
- `frontend/src/Home.jsx`, `Identify.jsx` (new) and `App.jsx` (navigation). `Identify.jsx`
  is a minimal screen that Student 1 can restyle; it needs only `POST /api/identify`.
- `frontend/index.html`: page title.
- `tests/user_features/test_identify.py`: new tests. Docs updated to match.

## Known limits

- Camera capture uses the browser's file picker (`capture`), which opens the camera on phones;
  desktop browsers show the normal file dialog.
- The first identification loads the model and may be slower than the 3 s target.
- HTTPS and weekly backups (SDD 3.3, 6.6) are deployment tasks.
