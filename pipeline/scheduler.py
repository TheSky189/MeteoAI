"""Periodic collector with durable cycle status and independent task failures."""
import json
import os
import subprocess
import sys
import time
from datetime import datetime,timezone,timedelta
from pathlib import Path

def commands():
    station=os.environ["STATION_ID"]
    lat=os.environ["STATION_LATITUDE"]
    lon=os.environ["STATION_LONGITUDE"]
    if not station.isalnum() or not -90<=float(lat)<=90 or not -180<=float(lon)<=180:
        raise ValueError("Configure a valid station and coordinates")
    result=[[sys.executable,"-m","pipeline.capture","--station",station,"--latitude",lat,"--longitude",lon]]
    if os.getenv("AEMET_API_KEY"):
        result.append([sys.executable,"-m","pipeline","--station",station])
    result.append([sys.executable,"-m","pipeline.prospective"])
    if os.getenv("DATABASE_URL"):
        result.append([sys.executable,"-m","pipeline.postgres"])
    if os.getenv("BACKUP_ENABLED","1")=="1":
        result.append([sys.executable,"-m","pipeline.auto_backup"])
    return result

def utcnow():return datetime.now(timezone.utc).isoformat()

def cycle(tasks,path=Path("data/collector-status.json"),run=subprocess.run,interval=21600):
    status={"started_at":utcnow(),"tasks":[]}
    for task in tasks:
        item={"task":task[2],"started_at":utcnow(),"ok":False}
        try:
            run(task,check=True,timeout=3600)
            item["ok"]=True
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired,OSError) as exc:
            item["error"]=type(exc).__name__
            print(f"Collection failed: {task[2]}",flush=True)
        item["finished_at"]=utcnow()
        status["tasks"].append(item)
    status["finished_at"]=utcnow()
    status["next_scheduled_at"]=(datetime.fromisoformat(status["finished_at"])+timedelta(seconds=interval)).isoformat()
    status["ok"]=all(t["ok"] for t in status["tasks"])
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(status,indent=2),encoding="utf-8")
    tmp.replace(path)
    print(json.dumps(status),flush=True)
    return status

def main():
    tasks=commands()
    interval=int(os.getenv("COLLECTION_INTERVAL_SECONDS","21600"))
    if interval<900:
        raise ValueError("Collection interval must be at least 900 seconds")
    while True:
        cycle(tasks,interval=interval)
        time.sleep(interval)
if __name__=="__main__":
    main()
