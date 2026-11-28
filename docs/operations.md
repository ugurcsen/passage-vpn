# Operations

## Backups

The panel creates **file-only** ZIP archives under `<PASSAGE_DATA_DIR>/backups`.
Each archive contains `pki/`, `config/`, `ccd/` and `manifest.json`. The
PostgreSQL database is not embedded in the archive.

Create and download an archive from **Admin → Backups** (or
`POST /api/admin/backups`).

### Database dump

Run this on the host or database container before/after a file backup:

```bash
# Bundled database (Compose profile local-db)
docker compose --profile local-db exec -T db pg_dump -U passage -d passage -Fc > passage.dump

# Restore (destructive — stop the backend first)
docker compose --profile local-db stop backend
docker compose --profile local-db exec -T db pg_restore -U passage -d passage --clean --if-exists < passage.dump
docker compose --profile local-db start backend
```

For a remote database, point `pg_dump`/`pg_restore` at `PASSAGE_DB_URL` instead.

Restore ordering: restore the PostgreSQL dump first, then use **Admin →
Backups → Restore** for the file assets, then start the backend.

## Migrating from SQLite (pre-v0.2.0)

SQLite is no longer supported. Before upgrading an older installation:

1. Keep the old data directory and create a file backup from the old panel.
2. Export the SQLite **data** into an empty PostgreSQL database with a converter
   (for example `pgloader`) or a custom ETL. Do not load a `sqlite3 .dump` file
   directly: its DDL is not PostgreSQL-compatible. No migration tool is bundled.
3. Start v0.2.0 against that empty schema so Flyway creates the canonical tables,
   then import the converted rows.
4. Restore the file assets from the backup and verify login, users and
   certificates before retiring the old stack.
