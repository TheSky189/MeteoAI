"""Score actual archived snapshots after observations arrive; no retroactive forecasts."""
import argparse,json,math
from collections import defaultdict
from contextlib import closing
from datetime import datetime,date,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from .store import connect

def evaluate(conn,as_of):
    if as_of.utcoffset() is None:raise ValueError("Aware cutoff required")
    chosen={}
    sql="""SELECT f.station,f.valid_day,f.retrieved_at,f.timezone,f.source,f.model,
    f.temp_max,f.temp_min,f.precipitation,f.rain_probability,o.temp_max,o.temp_min,
    o.precipitation,o.precipitation_trace,o.retrieved_at
    FROM forecast_snapshots f JOIN observations o ON f.station=o.station AND f.valid_day=o.day"""
    for station,day,stamp,zone,source,model,hi,lo,rain,prob,ahi,alo,arain,trace,label in conn.execute(sql):
        try:
            captured=datetime.fromisoformat(stamp);available=datetime.fromisoformat(label)
            valid=date.fromisoformat(day);tz=ZoneInfo(zone)
            if captured.utcoffset() is None or available.utcoffset() is None:continue
            lead=(valid-captured.astimezone(tz).date()).days
            if lead not in range(1,8) or available>as_of or available<=captured or available.astimezone(tz).date()<=valid:continue
            key=(station,source,model,lead,day)
            if key not in chosen or captured>chosen[key][0]:
                chosen[key]=(captured,hi,lo,prob,ahi,alo,arain,trace)
        except (ValueError,TypeError,KeyError):continue
    scores=defaultdict(list)
    for (station,source,model,lead,day),(_,hi,lo,prob,ahi,alo,arain,trace) in chosen.items():
        for target,p,y in (("max",hi,ahi),("min",lo,alo),("rain",prob,None if arain is None or trace else int(arain>=.1))):
            if p is None or y is None or not all(math.isfinite(v) for v in (p,y)):continue
            if target=="rain" and not 0<=p<=1:continue
            scores[station,source,model,lead,target].append((day,(p-y)**2 if target=="rain" else abs(p-y)))
    return {"kind":"prospective_numerical_baseline","as_of":as_of.isoformat(),"results":[
        dict(station=k[0],source=k[1],model=k[2],lead_days=k[3],target=k[4],metric="brier" if k[4]=="rain" else "mae",
            count=len(v),score=sum(x[1] for x in v)/len(v),start=min(x[0] for x in v),end=max(x[0] for x in v))
        for k,v in sorted(scores.items())],
        "note":"Latest archived snapshot per station/provider/model/day/lead; rain event >=0.1 mm, provider probability may use a different event definition. No AI predictions scored."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="data/weather.sqlite3")
    p.add_argument("--out",default="data/prospective-report.json")
    a=p.parse_args()
    with closing(connect(a.db)) as conn:
        exists=conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='forecast_snapshots'").fetchone()
        as_of=datetime.now(timezone.utc)
        report=evaluate(conn,as_of) if exists else {"kind":"prospective_numerical_baseline","results":[],"note":"No snapshots yet"}
        from .shadow import evaluate as shadow_evaluate
        report["shadow_results"]=shadow_evaluate(conn,as_of)
        report["shadow_note"]="Paired experimental predictions only; no automatic production approval. Rain event definition may differ from provider probability."
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(report,indent=2),encoding="utf-8")
    tmp.replace(path)
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
