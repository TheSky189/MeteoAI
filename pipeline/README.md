# Data ingestion (v0.2 foundation)
From the repository root, install backend requirements, set AEMET_API_KEY in your environment, then run:
```sh
python -m pipeline --station 0200E --start 2025-01-01 --end 2025-01-31
python -m pipeline --station 0200E
```
The second command resumes from the latest stored observation with seven days of overlap. Explicit dates can repair older gaps. Data is saved to data/weather.sqlite3, excluded from Git. Missing and trace precipitation remain distinct from zero. Invalid batches fail without saving partial rows. Requests use bounded date windows and no credential is persisted. This is a local SQLite implementation; PostgreSQL, Redis, Spark/Parquet, archived forecasts, retry/backoff and scheduled execution remain planned. Live AEMET validation requires your own key.
