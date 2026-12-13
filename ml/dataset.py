"""Pair archived forecasts with observations; exclude same-day snapshots."""
from datetime import datetime, date
from zoneinfo import ZoneInfo
import csv

def examples(conn):
    sql="""SELECT f.station,f.valid_day,f.retrieved_at,f.timezone,f.source,f.model,
    f.temp_max,f.temp_min,f.precipitation,f.rain_probability,
    o.temp_max,o.temp_min,o.precipitation,o.precipitation_trace,o.retrieved_at
    FROM forecast_snapshots f JOIN observations o
    ON f.station=o.station AND f.valid_day=o.day
    ORDER BY f.valid_day,f.station,f.retrieved_at"""
    for station,day,stamp,zone,source,model,hi,lo,rain,prob,actual_hi,actual_lo,actual_rain,trace,label_stamp in conn.execute(sql):
        captured=datetime.fromisoformat(stamp)
        valid=date.fromisoformat(day)
        lead=(valid-captured.astimezone(ZoneInfo(zone)).date()).days
        if lead < 1:
            continue
        yield dict(station=station,valid_day=day,retrieved_at=stamp,lead_days=lead,source=source,model=model,
                   forecast_max=hi,forecast_min=lo,forecast_precipitation=rain,rain_probability=prob,
                   observed_max=actual_hi,observed_min=actual_lo,observed_precipitation=actual_rain,
                   observed_trace=trace,label_retrieved_at=label_stamp)

def export(conn, path):
    rows=list(examples(conn))
    if not rows:
        raise ValueError("No matching future-day forecasts and observations")
    with open(path,"w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
