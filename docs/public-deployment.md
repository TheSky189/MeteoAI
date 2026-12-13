# Public deployment (optional, not provisioned)
Use a maintained Linux VPS with Docker Engine and Compose v2.24.4+ (supports reset tags), a public hostname pointing to the VPS, firewall allowing TCP 80/443 and restricted SSH. Review Open-Meteo and map tile terms and quotas before allowing public use. No cloud account or domain is created by this repository.
Set METEOAI_DOMAIN in local .env, then:
```sh
docker compose -f docker-compose.yml -f compose.public.yml config --quiet
docker compose -f docker-compose.yml -f compose.public.yml up --build -d --wait --wait-timeout 120
```
Caddy terminates HTTPS with automatic certificates; backend/frontend host port bindings are removed. Only Caddy ports are published. Public API restricts routes and applies a global in-process budget (120 units/minute, map grid costs nine, max 12 concurrent requests). This is a conservative single-process budget, not distributed per-user abuse prevention. A public deployment still needs real load tests, upstream quota monitoring, TLS validation, firewall verification and operational review. Do not add the experimental ML overlay to a public deployment. The location AI endpoint and direct correction are disabled; the frontend may show an unavailable experimental AI panel. Default local deployment remains unchanged.
For collection, use the data profile with a valid local AEMET key and database configuration as described in beta.md. Worker status is written atomically to data/collector-status.json each cycle. Run on a persistent host; inspect the file and logs, not just container running status.
```sh
docker compose exec worker cat data/collector-status.json
docker compose exec worker python -m pipeline.backup --out data/backups/weather-2026-12-13.sqlite3
docker compose cp worker:/app/data/backups/weather-2026-12-13.sqlite3 ./weather-backup.sqlite3
```
Use a unique backup filename each run; store backups off-host and test restoration. SQLite backups include shadow records; PostgreSQL mirror does not yet include shadow records. No automatic backup schedule or public host is configured.
