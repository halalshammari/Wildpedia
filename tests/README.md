# Verification

Database smoke queries are preserved in `database/`. Run them against a fresh,
seeded development database using the commands in `../docs/setup.md`.
Expected seed size: 50 unique animal labels, aligned with the model class list.
These queries display results; they are not a comprehensive assertion suite.

After starting the backend, check `/`, `/api/species`, `/api/species?name=bear`,
and a returned species UUID. A valid nonexistent UUID should return 404 and an
invalid UUID should return 422. Check frontend search, filters and detail views.
Automated authentication, favorites and scan-history tests live in `user_features/`;
see `../docs/student3.md` for the disposable PostgreSQL test setup. Identification tests (`user_features/test_identify.py`) use a stubbed model, so they need
no PyTorch or weights. A real-model end-to-end check remains manual. See `../docs/verification.md` for what was actually run during import.
