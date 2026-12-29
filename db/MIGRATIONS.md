# Database migrations

This app stores data in Postgres tables named with the `hm_` prefix.

## Rules

1. Changes are additive only. Add columns or tables, and give new columns defaults. Do not rename or drop a column or table in place.
2. Every schema change bumps `hm_meta.schema_version`.
3. Every schema change gets a numbered file in `/db/migrations/`, for example `003_add_notes.sql`.
4. Update `/db/schema.sql` so it always matches the current schema.
5. The app must keep working if a row is missing a new column or has extra unknown fields.

`hm_meta.schema_version` is currently `3`. The app constant `APP_SCHEMA_VERSION` must match that number. If the database is newer than the app, the page asks the parent to refresh.

## Files

- `schema.sql` — current full schema
- `migrations/001_initial.sql` — earlier `hm_*` tables and `hm_meta`
- `migrations/002_hm_prefix.sql` — rename from the old unprefixed names, add `hm_meta`, keep a `behavior_log` view for the old live app
- `migrations/003_issues.sql` — add `hm_issues` and issue fields on agreements, indicators, and breaches
- `migrations/004_children.sql` — add `hm_children` so the parent can manage the child list in the app

The live database has already applied `002`, `003`, and the `hm_children` table. Do not re-run rename statements against production unless you are restoring an old copy.

## Moving off Supabase

1. In the app, use **Export all data** and keep the JSON file. That file is enough to restore later with **Import backup**.
2. Or take a Postgres dump of the `hm_*` tables only, for example:

```bash
pg_dump --data-only --table='hm_*' "$DATABASE_URL" > hm-backup.sql
```

3. Create the new database from `/db/schema.sql`, skipping the optional Supabase RLS section if the new host is plain Postgres.
4. Load the dump or import the JSON backup.
5. Rewrite only the `store` object at the top of `index.html` so `list`, `insert`, `update`, and `remove` talk to the new backend. Leave the rest of the page unchanged.
