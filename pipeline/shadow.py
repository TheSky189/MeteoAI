"""Append-only experimental predictions from newly captured snapshots only.
Never writes to the public forecast API. Only trusted, locally trained artifacts.
"""
import hashlib,json,math,os
from datetime import datetime,date,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from collections import defaultdict

SCHEMA="""CREATE TABLE IF NOT EXISTS shadow_predictions (
station TEXT NOT NULL, valid_day TEXT NOT NULL, retrieved_at TEXT NOT NULL,
source TEXT NOT NULL, model TEXT NOT NULL, version TEXT NOT NULL, target TEXT NOT NULL,
predicted_at TEXT NOT NULL, lead_days INTEGER NOT NULL, baseline REAL NOT NULL, prediction REAL NOT NULL,
PRIMARY KEY(station,valid_day,retrieved_at,source,model,version,target))"""

def load_candidate(folder):
    import joblib
    path=Path(folder)
    m=json.loads((path/"manifest.json").read_text(encoding="utf-8"))
    if m["schema_version"]!=1 or m["kind"]!="prospective_training_candidate":raise ValueError("Not a candidate")
    version=m["version"]
    if not version or version!=os.environ.get("METEOAI_SHADOW_VERSION"):raise ValueError("Version mismatch")
    created=datetime.fromisoformat(m["created_at"])
    if created.utcoffset() is None or created>datetime.now(timezone.utc):raise ValueError("Invalid creation time")
    allowed={f"{t}.{e}" for t in ("max","min","rain") for e in ("json","joblib")}
    for name,digest in m["files"].items():
        if name not in allowed:raise ValueError("Unexpected file")
        p=path/name
        if p.is_symlink():raise ValueError("Symlink rejected")
        with p.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:raise ValueError("Digest mismatch")
    models={}
    for t in ("max","min","rain"):
        if f"{t}.json" not in m["files"]:raise ValueError("Missing report")
        r=json.loads((path/f"{t}.json").read_text(encoding="utf-8"))
        if r["selected"]=="baseline":continue
        if f"{t}.joblib" not in m["files"]:raise ValueError("Missing artifact")
        models[t]=(r,joblib.load(path/f"{t}.joblib"))
    return version,created,models

def record(conn,rows,candidate,now):
    if now.utcoffset() is None:raise ValueError("Aware prediction time required")
    version,created,models=candidate
    conn.execute(SCHEMA)
    out=[]
    for r in rows:
        stamp=datetime.fromisoformat(r["retrieved_at"])
        tz=ZoneInfo(r["timezone"])
        day=date.fromisoformat(r["valid_day"])
        if stamp.utcoffset() is None or not created<=stamp<=now:continue
        # Only the current capture batch, never replay historical snapshots.
        if (now-stamp).total_seconds()>900:continue
        lead=(day-stamp.astimezone(tz).date()).days
        if lead not in range(1,8) or now.astimezone(tz).date()!=stamp.astimezone(tz).date():continue
        x=[r["temp_max"],r["temp_min"],r["precipitation"],r["rain_probability"],lead]
        if any(v is None or not math.isfinite(v) for v in x):continue
        if x[0]<x[1] or x[2]<0 or not 0<=x[3]<=1:continue
        base=dict(max=x[0],min=x[1],rain=x[3])
        preds={}
        for t,(meta,model) in models.items():
            if (meta["station"],meta["source"],meta["model"])!=(r["station"],r["source"],r["model"]):continue
            if date.fromisoformat(meta["holdout_end"])>=stamp.astimezone(tz).date():continue
            if t=="rain":
                estimator,cal=model
                p=float(cal.predict(estimator.predict_proba([x])[:,1])[0])
            else:p=base[t]+float(model.predict([x])[0])
            if math.isfinite(p) and (0<=p<=1 if t=="rain" else -90<=p<=60):preds[t]=p
        if preds.get("min",base["min"])>preds.get("max",base["max"]):
            preds.pop("min",None);preds.pop("max",None)
        for t,p in preds.items():
            out.append((r["station"],r["valid_day"],r["retrieved_at"],r["source"],r["model"],version,t,now.astimezone(timezone.utc).isoformat(),lead,base[t],p))
    with conn:
        conn.executemany("INSERT OR IGNORE INTO shadow_predictions VALUES (?,?,?,?,?,?,?,?,?,?,?)",out)
    return len(out)

def evaluate(conn,as_of):
    if as_of.utcoffset() is None:raise ValueError("Aware cutoff required")
    conn.execute(SCHEMA)
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='forecast_snapshots'").fetchone():return []
    sql="""SELECT s.station,s.source,s.model,s.version,s.target,s.lead_days,s.valid_day,s.retrieved_at,s.predicted_at,
    s.baseline,s.prediction,f.timezone,o.temp_max,o.temp_min,o.precipitation,o.precipitation_trace,o.retrieved_at
    FROM shadow_predictions s JOIN observations o ON s.station=o.station AND s.valid_day=o.day
    JOIN forecast_snapshots f ON s.station=f.station AND s.valid_day=f.valid_day AND s.retrieved_at=f.retrieved_at AND s.source=f.source AND s.model=f.model"""
    chosen={}
    for station,source,model,version,target,lead,day,stamp,predicted,b,p,zone,hi,lo,rain,trace,label in conn.execute(sql):
        try:
            st,pt,lt=map(datetime.fromisoformat,(stamp,predicted,label))
            tz=ZoneInfo(zone);valid=date.fromisoformat(day)
            if any(t.utcoffset() is None for t in (st,pt,lt)):continue
            if not st<=pt<lt<=as_of or pt.astimezone(tz).date()>=valid or lt.astimezone(tz).date()<=valid:continue
            if lead!=(valid-st.astimezone(tz).date()).days or lead not in range(1,8):continue
            y=hi if target=="max" else lo if target=="min" else None if rain is None or trace else int(rain>=.1)
            if y is None or not all(math.isfinite(v) for v in (b,p,y)):continue
            if target=="rain" and not (0<=b<=1 and 0<=p<=1):continue
            k=(station,source,model,version,target,lead,day)
            if k not in chosen or st>chosen[k][0]:chosen[k]=(st,b,p,y)
        except (ValueError,TypeError,KeyError):continue
    scores=defaultdict(list)
    for k,(_,b,p,y) in chosen.items():
        error=lambda v:(v-y)**2 if k[4]=="rain" else abs(v-y)
        scores[k[:-1]].append((k[-1],error(b),error(p)))
    return [dict(station=k[0],source=k[1],model=k[2],version=k[3],target=k[4],lead_days=k[5],metric="brier" if k[4]=="rain" else "mae",
        count=len(v),baseline=sum(x[1] for x in v)/len(v),shadow=sum(x[2] for x in v)/len(v),start=min(x[0] for x in v),end=max(x[0] for x in v))
        for k,v in sorted(scores.items())]
