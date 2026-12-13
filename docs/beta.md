# v1.0 Beta readiness
Status: candidate only, not a released version.
## Windows quick start
Open Docker Desktop, then in CMD run:
```cmd
cd /d %USERPROFILE%
git clone https://github.com/TheSky189/MeteoAI.git
cd MeteoAI
docker compose up --build
```
For an existing clone use git pull origin main instead of cloning again. Open http://localhost:3000 or http://localhost:8000/docs. Stop with Ctrl+C or docker compose down; avoid down -v if retaining data.
## Research
Install backend and ML requirements locally. Set AEMET_API_KEY privately in your shell. Run python -m pipeline.research with --station, --latitude, --longitude, --start, --end (at least 101 days), and optionally --model and --timezone. Use independently verified station coordinates and available archive dates. Reports are retrospective only, not deployable model artifacts. No real-data results have been produced by this commit.
## Release gates
- Green unit, service, ML, Spark, browser, dependency audit and Docker smoke CI.
- Manual live provider checks including AEMET and Previous Runs.
- Confirm map tiles, browser permissions, mobile layout and local deployment.
- No AI skill claims without real independent evaluation. Keep baseline fallback.
- Review provider licensing, dependency lockfiles, privacy, rate limiting, TLS and operational security before public hosting.

## CI #10 findings
Browser and dependency audit jobs passed. Docker images built but the first health request received curl exit 56 (connection reset) during startup. Compose now waits for service health, with bounded retries and a frontend-to-backend proxy smoke check. These changes require a fresh CI run before acceptance.

## Real-data research workflow
Set AEMET_API_KEY in repository Settings > Secrets and variables > Actions. In Actions select Real-data research and Run workflow, supplying verified station coordinates and an archive date range. Only the retrospective evaluation report is uploaded as a short-lived artifact. Do not enter credentials into workflow inputs. The report is explicitly non-deployable; prospective validation remains mandatory before enabling AI correction.
