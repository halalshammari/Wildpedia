# Wildpedia

AI-Powered Animal Identification and Information System.

This branch organizes the existing team contributions. The encyclopedia database,
FastAPI endpoints and React interface are imported from the database ZIP. Ola's
training notebook, ResNet18 scripts and recorded results are imported from Drive.
Student 3 adds authentication, favorites and private scan-history screens/APIs.
Student 4 integrates the classification API (`POST /api/identify`), scan recording and the
Home/Identify screens; see [integration notes](docs/integration.md).
See also [Student 3 setup and handoff](docs/student3.md).

```text
backend/        FastAPI app, database connection and feature modules
frontend/       React encyclopedia and personal account screens
database/       PostgreSQL schema, seed and update scripts
ai_model/       Training source, Colab notebook and small result files
tests/          PostgreSQL user-feature tests and database queries
docs/           Setup, provenance, external resources and verification
```

See [setup](docs/setup.md), [external resources](docs/external-resources.md),
[import notes](docs/import-notes.md), and [verification](docs/verification.md).
The dataset and model weights remain external; credentials and generated files
are ignored. Imported results are historical evidence, not a new training run.
