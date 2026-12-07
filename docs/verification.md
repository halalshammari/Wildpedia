# Import verification — 2026-12-07

Passed:

- Compared 93 imported source/assets files with the original archives. Only the
  two documented backend relocation edits differ; SHA-256 provenance is recorded
  in `import-manifest.json`.
- Parsed all imported Python source and JSON; parsed the notebook and confirmed
  code outputs are cleared.
- Confirmed all 50 SQL seed labels match the starter class list and exported
  model class ordering.
- Downloaded checkpoint and checked actual byte size (44,889,163) against Drive
  metadata; SHA-256 is in `ai_model/models/resources.json`. No checkpoint execution.
- Scanned imported text for common token/private-key patterns; no matches.
  Only placeholder database credentials are present in `.env.example`.
- Confirmed ignore rules exclude local credentials, model weights, raw dataset
  archives, node_modules and build output while permitting the example env file
  and model metadata.
- Installed backend dependencies in an isolated temporary environment. FastAPI
  TestClient smoke checks passed for home, species list, parameterized search,
  missing species (404) and invalid UUID (422), with a stub database.
- `npm ci --ignore-scripts`, `npm run build` and `npm run lint` passed using
  Node.js 24.11.1 with the unchanged supplied frontend lockfile.
- Whitespace review found preserved Windows CRLF line endings and an existing
  whitespace-only line at `database/schema.sql:35`. With CRLF accepted, that
  source line is the only warning; original source bytes were retained.

Limitations and follow-up:

- Live PostgreSQL schema, constraints and queries were not executed: no PostgreSQL
  client/server is installed and the Docker daemon is unavailable. The original
  contributor's screenshots and README results are historical, not a rerun.
- No browser end-to-end test, training rerun or model inference was performed.
- `npm audit` reports one low-severity minimatch vulnerability (affected range
  11.0.6–11.0.9). A fix is available; dependency upgrades are deferred to preserve
  the supplied lockfile in this import.
- Recorded model test Top-1 accuracy is 0.9088888889 (90.89%), from Ola's metrics,
  not independently reproduced here.
- All requested Drive resources were accessible. Dataset contents were left
  external and were not downloaded. The notebook retains its original Colab paths.
- Application functionality remains unfinished in the explicitly marked modules.
