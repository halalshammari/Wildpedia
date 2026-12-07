# Import provenance and decisions

Base: existing GitHub `main` commit `e0022995a1d7180d06338bed51efb334c6f66b4a`.
Existing Git history and Python ignore rules are preserved. The original README
was expanded. No unrelated workspace documents were imported.

The earlier chat attachment `wildpedia_database.zip` was recovered through the
chat's attachment path; `/mnt/data` does not exist on this desktop.

| Original ZIP location | Repository location |
| --- | --- |
| Root schema, seed, updates and species.csv | database/ |
| Implementation Python files and requirements | backend/ |
| Implementation/species_api.py | backend/encyclopedia/species_api.py |
| Implementation/frontend/ | frontend/ |
| test_queries.sql and final_validation.sql | tests/database/ |
| Implementation/README.md | docs/original-database-README.md |

Only two functional relocation edits were needed: the API router import in
`backend/main.py` and the thumbnail destination in `backend/prepare_images.py`.
Original SQL, frontend source and AI scripts are preserved. The original database
README is historical and contains old paths and contributor-reported test results;
use `setup.md` for current paths. The existing frontend README is Vite template text.

Excluded from the archive: `wildpedia.backup` (opaque database snapshot, unnecessary
for source setup and potentially stale) and testing screenshots (historical evidence,
not executable tests). Both remain in the original ZIP. No secrets, local .env,
training image archive, virtual environment or trained weights are imported.
The 50 small encyclopedia images are application assets supplied in the ZIP.

The notebook's code is preserved while outputs and cell metadata are cleared.
The starter ZIP's `README_AR.md` remains available in `ai_model/`.
Authentication, favorites, scan history and classification have explicit placeholders.
Their tables exist, but their application functionality is not implemented.
