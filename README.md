# MeteoAI

Independent open-source weather platform by TheSky189. **v0.9.0 independent holdout and model governance preview (not a production release).**

## What works in this version
- FastAPI endpoints for city search and current/daily/hourly numerical forecasts from Open-Meteo.
- Responsive ES/CA/EN/ZH Next.js dashboard, city search and 7/14-day outlook, 24-hour timeline, geolocation and weather details.
- Forecast-source attribution, retrieval timestamp and error handling.
- Leakage-aware evaluation primitives and deterministic unit tests.
- Docker Compose and CI configuration.

No proprietary AI forecast is generated yet. Open-Meteo output is numerical forecast data, not official AEMET alerts.

## Quick start
Install Docker with Compose, then run:
```sh
docker compose up --build
```
Web: http://localhost:3000 · API docs: http://localhost:8000/docs

For local development use Python 3.12 and Node 22:
```sh
cd backend
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```
In another terminal:
```sh
cd frontend
npm install
npm run dev
```

## Tests
From repository root after installing backend dev requirements:
```sh
python -m pytest -q tests
cd backend
python -m pytest -q tests
cd ../frontend
npm install
npm run typecheck
npm run build
```

## Historical observations
The [data pipeline](pipeline/README.md) supports incremental AEMET ingestion, validation and SQLite storage. Set your own AEMET_API_KEY before running it. No live AEMET test has been performed yet.

## Forecast archive
Capture real numerical forecasts and join them with later station observations using the [forecast archive guide](docs/forecast-data.md). This records retrieval timestamps, not inferred model issue times.

## Optional data services
See [data services](docs/data-services.md) for historical fixed-lead forecasts, PostgreSQL mirroring, Redis forecast caching, the collection worker and Spark Parquet export. The data profile is opt-in; live integration verification is pending.

## Experimental AI training
See [AI training](docs/ai-training.md) for chronological Random Forest, XGBoost and LightGBM residual correction and baseline acceptance. No real-world trained model is shipped.

## Experimental inference and rain calibration
See [inference documentation](docs/ai-inference.md) for retrospective daily aggregation, calibrated rain probability and opt-in local model inference. No real-world trained model is shipped.

## Model deployment
See [collection and deployment](docs/deployment-ml.md) for the opt-in ML Docker image, prospective dataset export and integration tests.

## Web dashboard
See [web documentation](docs/web.md) for favorites, interactive charts, localization, and the MapLibre location map. Actual ML library and Spark integration checks are configured in CI; live data training remains pending.

## Beta readiness
See [Beta checklist](docs/beta.md) for Windows deployment, real-data research and release gates. This is not a published Beta.

## Real-data results
See [first experiment](docs/research-first-run.md) and the website /research page. The expanded research workflow compares three ML libraries, simple bias correction and rain classification using separate chronological holdout data. No deployable model is produced.

## Calibration research
See [second experiment](docs/research-second-run.md) for archived multi-model results and the v3 protocol. The continuous data worker now scores genuinely archived numerical forecasts after observations arrive. No prospective AI scores or deployable calibrated models are claimed.

## Independent holdout and model governance
See [third experiment and v4 protocol](docs/research-third-run.md). The next run uses a new calendar holdout; the historical reports remain non-deployable. Model artifacts require an explicit local approval gate and digest verification. A continuously running data worker is still required for prospective evaluation.

## Roadmap
- Remaining v0.2: live integration verification, historical daily training alignment and scalable ingestion.
- v0.3: Random Forest, LightGBM and XGBoost forecast correction; rolling-origin validation, calibration, uncertainty.
- v0.4+: API persistence, MapLibre maps, ES/CA/EN/ZH, analytics dashboard and automated updates.
- v2.0: verified end-to-end deployment and public release.

## Attribution and data
Inspired by the earlier [P3 Meteo BigData academic project](https://github.com/TheSky189/PROJECT-PREDICCION-METEOROLOGICA) by Jiajiao Xu and Jordi Vidal. This repository starts with new implementation code. Data from [Open-Meteo](https://open-meteo.com/); review provider usage terms before commercial deployment. Keep API keys in local environment or secret stores.

MIT license applies to repository code, not third-party data.
