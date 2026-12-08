# Classification

`POST /api/identify` (multipart field `file`) identifies one JPEG/PNG image (max 10 MB)
with the ResNet18 model in `ai_model/` and attaches the matching `species` record.

- Guests get a result; nothing is stored. Logged-in users also get the scan recorded in
  `scan_history` (image kept in `PRIVATE_UPLOAD_DIR`) and a `scan_id` in the response.
- `confidence` in the response is a percentage (0-100); the database stores 0-1.
- `CONFIDENCE_THRESHOLD` in `.env` sets the minimum confidence (default 0.60).
- Errors: 400 invalid image, 413 too large, 415 not JPEG/PNG, 401 bad token, 503 model
  unavailable (the rest of the API keeps working). If only saving the scan fails, the
  result is still returned with a `save_warning`.
- Requires `torch`/`torchvision` and `ai_model/models/best_model.pth` (see docs/setup.md).

Uses the existing schema in `database/schema.sql`; no competing schema.
