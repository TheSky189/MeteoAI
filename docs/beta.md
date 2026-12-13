# v1.0.0-beta.1 pre-release
The public-facing forecast is numerical Open-Meteo data. Research pages show four historical experiments, not operational AI forecasts. No production model is approved or shipped. The beta was published on 2026-12-13 at commit 4dcd05b14a5152375023cb581176cf34678544ef after successful CI. Future release tags must point to a green CI commit.
## Quick start
Install Docker Desktop or Docker Engine with Compose v2.
```sh
git clone https://github.com/TheSky189/MeteoAI.git
cd MeteoAI
docker compose up --build -d --wait --wait-timeout 120
docker compose ps
```
For an existing checkout run git pull origin main. Open http://localhost:3000, /research, and http://localhost:8000/docs. Stop with docker compose down. Do not remove volumes unless intending to delete archived data.
## Continuous collection
Copy .env.example to .env locally. Enter station 0200E, latitude 41.4183333333, longitude 2.1241666667 for Fabra, your own AEMET_API_KEY, a strong POSTGRES_PASSWORD and matching URL-encoded DATABASE_URL. Never commit .env. GitHub Secrets are not automatically available on the host.
```sh
docker compose --profile data up --build -d --wait --wait-timeout 120
docker compose logs -f worker
docker compose exec worker python -m pipeline.prospective
```
The worker defaults to six-hour cycles and persists SQLite in weather_data; PostgreSQL mirrors the existing ingestion tables, not shadow predictions. The host must remain running. No scheduled cloud collection is enabled. Back up weather_data securely. A data profile start is not proof of successful external collection; inspect worker logs and report sample counts.
## Shadow testing
See [shadow guide](shadow.md). Only locally trusted versioned candidates, never the retrospective reports, are eligible. No automatic production approval.
## Release gates
- Verify green CI for the exact release commit: unit/API, browser, ML, Spark, services, dependency audit and Docker smoke.
- Verify research report source, no secret leakage, and numerical fallback.
- Manually test mobile UI, map and GPS, live provider availability, and persistent worker.
- Review licensing, privacy, rate limiting, TLS, backups and dependency reproducibility before internet-facing hosting. Local ports remain bound to loopback.
- Production AI separately requires fresh matched prospective evidence and explicit approval. Historical interval coverage is not a guaranteed future probability.
