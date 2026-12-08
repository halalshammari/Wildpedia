# Local setup

## Database

Use PostgreSQL 13 or newer (the contributor used PostgreSQL 19), Python 3.10+
and a Node.js version compatible with the imported Vite lockfile. No environment
or dependency version was silently replaced during import.

From the repository root, create a **new empty development database** and run:

```sh
createdb -h localhost -U postgres wildpedia
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f database/schema.sql
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f database/schema_update.sql
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f database/seed_species.sql
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f database/update_conservation.sql
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f tests/database/test_queries.sql
psql -h localhost -U postgres -d wildpedia -v ON_ERROR_STOP=1 -f tests/database/final_validation.sql
```

Schema scripts are not repeatable migrations; do not apply them over an existing
team database. Seed metadata is provisional. `species.csv` is a small supplied
reference, not a replacement for the full SQL seed. The opaque backup was excluded;
SQL is the reproducible source for this baseline.

## Backend

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Edit .env with your own local database credentials and generated JWT_SECRET.
python test_connection.py
python -m uvicorn main:app --reload
```

On Windows, activate with `.venv\Scripts\Activate.ps1` and use
`Copy-Item .env.example .env`. Keep `.env` private.
Open http://127.0.0.1:8000/docs. Run from `backend/` so the existing imports resolve.
The connection script reports errors but is not an automated pass/fail test.

## Frontend

In a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. Its development proxy sends `/api` requests to
port 8000. `npm run build` builds the interface; production hosting must route
`/api` to FastAPI. The 50 supplied encyclopedia thumbnails are included; the
training dataset is not. Optional `python prepare_images.py` from `backend/`
regenerates those thumbnails from an external local dataset and overwrites them.

## AI model

See [external resources](external-resources.md). From `ai_model/`, create a
separate virtual environment and install `requirements.txt`. Download the verified
checkpoint to `models/best_model.pth`, then:

```sh
python scripts/predict.py /absolute/path/to/animal.jpg
```

Use only the team's verified checkpoint. Training is optional and is not part of
application startup. To retrain, download/extract the external dataset, then:

```sh
python scripts/inspect_dataset.py --root /absolute/path/to/animals
python scripts/prepare_data.py --source /absolute/path/to/animals --output data/processed
python scripts/train.py --data data/processed --epochs 12 --batch-size 16
```

The supplied preparation script deletes and rebuilds its output directory; use
only the disposable `data/processed` location. The notebook preserves Ola's Colab
workflow, including `/content/drive/MyDrive/Wildpedia` and starter ZIP paths.
Adapt those Drive paths to your own copy; it is not a local application launcher.
The backend uses the same checkpoint: place it at `ai_model/models/best_model.pth` before
using `POST /api/identify` (see below).

## Running the whole application

1. Database: create and seed it once (see Database above).
2. Backend: `pip install -r requirements.txt` now also installs `torch` and `torchvision`.
   Set `DB_*` and `JWT_SECRET` in `backend/.env`; optionally `CONFIDENCE_THRESHOLD`.
3. Download the verified checkpoint to `ai_model/models/best_model.pth`.
4. `python -m uvicorn main:app --reload` from `backend/`, `npm run dev` from `frontend/`.

If PyTorch or the checkpoint is missing, the API still starts; only `/api/identify`
returns 503 and the encyclopedia and account features keep working.

## Student 3 account features

See [Student 3 guide](student3.md) for JWT_SECRET setup, account/favorites/history
usage and the classification integration handoff.
