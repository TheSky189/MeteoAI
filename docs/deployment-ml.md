# Collect real data and deploy a trusted model

Use a verified station ID and coordinates, with your own AEMET key. The data profile continuously captures forecasts and observations. It does not manufacture historical issue or observation availability timestamps.

For local collection, install backend requirements and ml/requirements.txt, then use pipeline.capture and python -m pipeline as documented. Export matching records with python -m pipeline.export_dataset. Train using python -m ml.train --dataset data/training.csv --station YOUR_STATION. The training command requires enough independent days and labels available before each cutoff. The retrospective archive is separate and is not accepted as prospective data.

For model deployment set METEOAI_ARTIFACT_PATH to the absolute path of a completed, trusted training output directory (not its parent). Then run:
```sh
docker compose -f docker-compose.yml -f compose.ml.yml up --build
```
Only trusted local joblib artifacts are supported. The mount is read-only. Reproduce the training dependency versions in the inference image before production. API correction is opt-in and explicit; the dashboard continues showing numerical forecasts, because location-to-station matching and validated production artifacts are not available yet.

CI includes service-backed PostgreSQL and Redis checks. Live AEMET and Open-Meteo verification and full Spark integration remain separate. No real-world trained model is shipped.
