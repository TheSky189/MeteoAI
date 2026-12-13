# Forecast archive and training data

Capture a live Open-Meteo snapshot for a station using its verified coordinates:
```sh
python -m pipeline.capture --station STATION_ID --latitude LATITUDE --longitude LONGITUDE
```
Replace all placeholders with the actual station ID and coordinates. Run from repository root with backend requirements installed. Snapshots are stored in the same SQLite file as observations. Each capture records its retrieval time (not the model initialization time), provider, timezone and target date. The provider default model may change. The archive is forward-looking only: it does not backfill historical forecasts.

After collecting matching observations, export joined examples:
```sh
python -c "from pipeline.store import connect; from ml.dataset import export; c=connect('data/weather.sqlite3'); print(export(c,'data/training.csv')); c.close()"
```
Same-local-day and earlier snapshots are excluded. Observed values and observation retrieval timestamps are preserved; future training must enforce label availability at each cutoff, group duplicate snapshots by station/day/lead, and validate on rolling chronological folds. Station coordinates must match the observation site; city-center coordinates are not interchangeable. The export is not yet a trained model or proof of accuracy.

Historical previous-run ingestion, automated capture scheduling, PostgreSQL, Redis and Spark/Parquet remain planned.
