# Optional data services

The default web stack remains usable without credentials. For data collection, copy .env.example to .env and set a verified station ID, coordinates, a strong POSTGRES_PASSWORD and (optionally) AEMET_API_KEY. Run:
```sh
docker compose --profile data up --build -d
```
The worker captures live forecast snapshots and optionally fetches AEMET observations every six hours, then mirrors local tables into PostgreSQL. SQLite remains the local ingestion source. Data is persisted in named volumes. Redis caches the API forecast response for ten minutes and is not exposed publicly. Stop using docker compose --profile data down; do not use -v unless deleting data is intended.

Historical archive: run the worker image with python -m pipeline.backfill and explicit --station, --latitude, --longitude, --start, --end, --model. Use verified station coordinates. The Previous Runs API gives hourly fixed-lead forecasts, not exact initialization times. Nulls are preserved. Historical records are stored separately and not yet joined into daily training data. Provider coverage and access limits apply.

Spark: run the worker image with python -m pipeline.spark_export to export observations into data/parquet/observations. The current implementation loads local observations into memory before Spark writes Parquet; it is intended for small station datasets, not distributed-scale ingestion.

Live provider tests, PostgreSQL/Redis integration tests and a Spark smoke test are still required.
