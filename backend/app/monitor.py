"""Read-only local collector statistics. No credentials or raw subprocess logs."""
import json
import os
import sqlite3
from contextlib import closing
from datetime import date,datetime,timezone
from pathlib import Path
from fastapi import APIRouter,HTTPException
from starlette.responses import JSONResponse

router=APIRouter(prefix="/api/v1",tags=["Local monitoring"])

def stats(root):
    root=Path(root)
    result={"available":False,"observations":[],"forecasts":[],"shadow_predictions":0,"collector":None,"backups":[]}
    db=root/"weather.sqlite3"
    if db.is_file():
        with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as c:
            c.execute("PRAGMA query_only=ON")
            tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "observations" in tables:
                for station,n,start,end in c.execute("SELECT station,COUNT(*),MIN(day),MAX(day) FROM observations GROUP BY station ORDER BY station"):
                    expected=(date.fromisoformat(end)-date.fromisoformat(start)).days+1
                    result["observations"].append({"station":station,"count":n,"start":start,"end":end,"missing_within_span":max(0,expected-n)})
            if "forecast_snapshots" in tables:
                for station,n,latest,first,last in c.execute("SELECT station,COUNT(*),MAX(retrieved_at),MIN(valid_day),MAX(valid_day) FROM forecast_snapshots GROUP BY station ORDER BY station"):
                    result["forecasts"].append({"station":station,"count":n,"latest_capture":latest,"first_valid_day":first,"last_valid_day":last})
            if "shadow_predictions" in tables:result["shadow_predictions"]=c.execute("SELECT COUNT(*) FROM shadow_predictions").fetchone()[0]
            result["available"]=True
    try:
        raw=json.loads((root/"collector-status.json").read_text(encoding="utf-8"))
        result["collector"]={k:raw.get(k) for k in ("started_at","finished_at","next_scheduled_at","ok")}
        result["collector"]["tasks"]=[{k:t.get(k) for k in ("task","started_at","finished_at","ok","error")} for t in raw.get("tasks",[]) if t.get("task") in ("pipeline.capture","pipeline","pipeline.prospective","pipeline.postgres","pipeline.auto_backup")]
    except (OSError,ValueError,TypeError,AttributeError):pass
    result["backups"]=[{"name":p.name,"bytes":p.stat().st_size} for p in sorted((root/"backups").glob("weather-????-??-??.sqlite3"),reverse=True)[:90] if p.is_file() and not p.is_symlink()]
    result["checked_at"]=datetime.now(timezone.utc).isoformat()
    return result

@router.get("/monitor")
def monitor():
    if os.getenv("METEOAI_PUBLIC_MODE")=="1":raise HTTPException(404,"Not available")
    try:
        return JSONResponse(stats(os.getenv("METEOAI_MONITOR_DIR","/app/collector-data")),headers={"Cache-Control":"no-store"})
    except (OSError,sqlite3.Error,ValueError):raise HTTPException(503,"Collector statistics unavailable") from None
