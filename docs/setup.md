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
python ../ai_model/setup_model.py
python ../ai_model/check_model.py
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
3. From the repository root, run `python ai_model/setup_model.py` and then
   `python ai_model/check_model.py` in that same backend environment. The first command
   downloads and verifies the external checkpoint; the second runs real inference.
4. `python -m uvicorn main:app --reload` from `backend/`, `npm run dev` from `frontend/`.

If PyTorch or the checkpoint is missing, the API still starts; only `/api/identify`
returns 503 and the encyclopedia and account features keep working.

## Student 3 account features

See [Student 3 guide](student3.md) for JWT_SECRET setup, account/favorites/history
usage and the classification integration handoff.

## Repair the “identification temporarily unavailable” error

That message means the model failed to load or predict; it is not a low-confidence
result. The backend terminal logs the exception under “Animal identification model
failed”. A Git clone does not contain `best_model.pth` because weights are external.

After updating the code, activate the same virtual environment used to run FastAPI.
Run these commands **from the repository root**:

```sh
python -m pip install -r backend/requirements.txt
python ai_model/setup_model.py
python ai_model/check_model.py
```

Then stop/restart the backend from `backend/`:

```sh
python -m uvicorn main:app --reload
```

The setup command is safe to repeat: it skips an already verified model and never
replaces an existing file with an incomplete download or a Google Drive HTML page.
It verifies 44,889,163 bytes and the SHA-256 in `ai_model/models/resources.json`.
It downloads no dataset and performs no training. `--check` verifies without network.

The model check uses the included lion image. It must print an actual prediction
before the browser demo. If importing an AI library fails, make sure these commands
and Uvicorn use the **same Python environment**, and read the reported exception.
Use Python 3.13 for this setup. No GPU is required; the classifier uses CPU
when CUDA is unavailable. Existing database credentials and JWT_SECRET are unchanged.

A browser on a colleague's laptop uses the model on the machine running its backend.
Downloading the weights on another laptop will not repair that backend. Each fresh
backend installation needs the setup step once.
