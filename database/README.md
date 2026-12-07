# Database contribution

The supplied PostgreSQL scripts are preserved. Apply schema, schema_update,
seed_species and update_conservation in that order to a new development database.
See [setup](../docs/setup.md). User-related tables are present but their backend
features are unfinished. `species.csv` is not the full seed; use `seed_species.sql`.
