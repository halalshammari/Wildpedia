# Wildpedia

AI-Powered Animal Identification and Information System.

This branch organizes the existing team contributions. The encyclopedia database,
FastAPI endpoints and React interface are imported from the database ZIP. Ola's
training notebook, ResNet18 scripts and recorded results are imported from Drive.
Authentication, favorites, scan history and the classification API remain unfinished.

```text
backend/        FastAPI app, database connection and feature modules
frontend/       Existing React + Tailwind encyclopedia
database/      PostgreSQL schema, seed and update scripts
ai_model/       Training source, Colab notebook and small result files
tests/          Database queries and verification instructions
docs/           Setup, provenance, external resources and verification
```

See [setup](docs/setup.md), [external resources](docs/external-resources.md),
[import notes](docs/import-notes.md), and [verification](docs/verification.md).
The dataset and model weights remain external; credentials and generated files
are ignored. Imported results are historical evidence, not a new training run.
