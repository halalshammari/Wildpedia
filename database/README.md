# Database contribution

The supplied PostgreSQL scripts are preserved. Apply schema, schema_update,
seed_species and update_conservation in that order to a new development database.
See [setup](../docs/setup.md). User-related tables are used by the Student 3 backend features; no schema
changes are required. `species.csv` is not the full seed; use `seed_species.sql`.
