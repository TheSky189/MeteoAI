# MeteoAI

Independent open-source weather and AI research platform by TheSky189. **[v1.0.0-beta.1](https://github.com/TheSky189/MeteoAI/releases/tag/v1.0.0-beta.1) — published pre-release, December 13, 2026.** Development on main: v1.0.0-beta.2 candidate.

## Features
- ES/CA/EN/ZH weather dashboard, city search, favorites, geolocation, hourly and 7/14-day numerical forecasts.
- Interactive weather charts and MapLibre location/weather grid (not radar).
- FastAPI, Redis caching, SQLite observation and forecast archives, optional PostgreSQL mirroring and Spark export.
- Four real-data retrospective experiments using AEMET and Open-Meteo, with Random Forest, XGBoost, LightGBM, simple baselines, temporal validation and probability calibration.
- Opt-in continuous collection, versioned candidate manifests, experimental shadow predictions and paired prospective scoring.

The public forecast remains Open-Meteo numerical output. No production AI model is shipped or approved. This is not an official weather alert service.

## Quick start
Install Docker with Compose v2.
```sh
git clone https://github.com/TheSky189/MeteoAI.git
cd MeteoAI
docker compose up --build -d --wait --wait-timeout 120
```
Web: http://localhost:3000 · Research: http://localhost:3000/research · API: http://localhost:8000/docs

For existing clones run git pull origin main first. See [Beta deployment checklist](docs/beta.md) for Windows, persistent collection and optional data services.

## Research evidence
| Run | Scope | Report |
| --- | --- | --- |
| 1 | Daily maximum temperature | [JSON](frontend/app/research/first-report.json) |
| 2 | Three targets, three ML algorithms | [JSON](frontend/app/research/second-report.json) |
| 3 | Calibration and intervals | [JSON](frontend/app/research/third-report.json) |
| 4 | New 2026 calendar holdout | [JSON](frontend/app/research/fourth-report.json) |

Fourth run: mean across seven lead times, maximum MAE 1.732 vs 2.643°C, minimum MAE 1.316 vs 1.491°C, rain Brier 0.1594 vs climatology 0.1804. Retrospective only, Fabra station, not deployable. Interval coverage below 90% on average; historical archive lacks provider rain probabilities. See [methods and limitations](docs/research-fourth-run.md).

## Development and testing
Python 3.12 and Node 22.
```sh
python -m pip install -r backend/requirements-dev.txt
python -m pytest -q tests
cd backend
python -m pytest -q tests
cd ../frontend
npm install
npm run typecheck
npm run build
npx playwright install chromium
npm run test:e2e
```
CI additionally tests real ML libraries, PostgreSQL/Redis, Spark, Docker health and dependencies. See Actions for current results. The beta release commit passed all seven CI jobs ([CI #62](https://github.com/TheSky189/MeteoAI/actions/runs/49060491505), [CI #63](https://github.com/TheSky189/MeteoAI/actions/runs/49060893225)). See [release notes](docs/releases/v1.0.0-beta.1.md).

## Beta 2 development
See [dependency review](docs/dependency-review-beta2.md) and [optional public deployment](docs/public-deployment.md). Public mode is opt-in and not yet hosted. Collector cycle status and SQLite backup support are available.

## Documentation
- [Data pipeline](pipeline/README.md), [forecast archive](docs/forecast-data.md), [data services](docs/data-services.md)
- [Research protocol](docs/research-third-run.md), [fourth experiment](docs/research-fourth-run.md)
- [Local ML deployment](docs/deployment-ml.md), [shadow validation](docs/shadow.md), [Beta deployment](docs/beta.md)

## Attribution and data
Inspired by the earlier [P3 Meteo BigData academic project](https://github.com/TheSky189/PROJECT-PREDICCION-METEOROLOGICA) by Jiajiao Xu and Jordi Vidal. New implementation code. Data from [Open-Meteo](https://open-meteo.com/) and [AEMET OpenData](https://opendata.aemet.es/). Review provider licensing and usage terms before public or commercial deployment. Keep credentials in local environment or secret stores. MIT applies to repository code, not third-party data.

Local collector operations: [monitor and recovery](docs/monitor.md), http://localhost:3000/monitor (local only).
