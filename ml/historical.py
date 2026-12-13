"""Aggregate fixed-lead hourly archives for retrospective experiments only."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict
import csv

def aggregate(rows, zone="Europe/Madrid"):
    tz=ZoneInfo(zone)
    groups=defaultdict(dict)
    for station,model,stamp,lead,temp,rain in rows:
        t=datetime.fromisoformat(stamp)
        if t.utcoffset() is None:
            raise ValueError("UTC timestamps required")
        t=t.astimezone(timezone.utc)
        day=t.astimezone(tz).date()
        groups[station,model,day,lead][t]=(temp,rain)
    for (station,model,day,lead), hours in sorted(groups.items()):
        start=datetime.combine(day,datetime.min.time(),tz).astimezone(timezone.utc)
        end=datetime.combine(day+timedelta(days=1),datetime.min.time(),tz).astimezone(timezone.utc)
        expected={start+timedelta(hours=i) for i in range(int((end-start).total_seconds()/3600))}
        if set(hours)!=expected:
            continue
        temperatures=[v[0] for v in hours.values()]
        rains=[v[1] for v in hours.values()]
        yield dict(station=station,model=model,valid_day=day.isoformat(),lead_days=lead,
                   forecast_max=max(temperatures) if None not in temperatures else None,
                   forecast_min=min(temperatures) if None not in temperatures else None,
                   forecast_precipitation=sum(rains) if None not in rains else None,
                   source="Open-Meteo Previous Runs",availability="retrospective_unverified")

def export(conn,path,zone="Europe/Madrid"):
    sql="SELECT station,model,valid_at,lead_days,temperature,precipitation FROM historical_hourly"
    obs={(r[0],r[1]):r[2:] for r in conn.execute("SELECT station,day,temp_max,temp_min,precipitation,precipitation_trace,retrieved_at FROM observations")}
    rows=[]
    for row in aggregate(conn.execute(sql),zone):
        actual=obs.get((row["station"],row["valid_day"]))
        if actual is not None:
            row.update(zip(("observed_max","observed_min","observed_precipitation","observed_trace","label_retrieved_at"),actual))
            rows.append(row)
    if not rows:
        raise ValueError("No complete matching daily archives")
    with open(path,"w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
