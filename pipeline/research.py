"""Run a real-data retrospective experiment with explicit station metadata."""
import argparse
import os
from datetime import date
from pathlib import Path
from contextlib import closing
import json
import httpx
from .aemet import fetch,ranges
from .store import connect,save
from .previous_runs import download,save as save_hourly
from ml.historical import export
from ml.retrospective import evaluate
from ml.research_compare import evaluate as compare
from ml.research_calibrated import evaluate as calibrated
from ml.research_v4 import evaluate as v4
import csv

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--station",required=True)
    p.add_argument("--latitude",required=True,type=float)
    p.add_argument("--longitude",required=True,type=float)
    p.add_argument("--start",required=True,type=date.fromisoformat)
    p.add_argument("--end",required=True,type=date.fromisoformat)
    p.add_argument("--model",default="gfs_seamless")
    p.add_argument("--timezone",default="Europe/Madrid")
    p.add_argument("--compare",action="store_true")
    p.add_argument("--calibrated",action="store_true")
    p.add_argument("--holdout-start",type=date.fromisoformat)
    p.add_argument("--out",default="data/research")
    a=p.parse_args()
    key=os.environ.get("AEMET_API_KEY")
    if not key:p.error("AEMET_API_KEY must be configured")
    if (a.end-a.start).days<100:p.error("Select at least 101 calendar days")
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    with closing(connect(out/"weather.sqlite3")) as conn,httpx.Client(timeout=60,follow_redirects=False) as client:
        for first,last in ranges(a.start,a.end):
            save(conn,fetch(client,a.station,first,last,key))
            save_hourly(conn,download(client,a.station,a.latitude,a.longitude,first,last,a.model))
        export(conn,out/"historical.csv",a.timezone)
    with (out/"historical.csv").open(encoding="utf-8") as f:report=v4(csv.DictReader(f),str(a.holdout_start)) if a.holdout_start else (calibrated if a.calibrated else compare if a.compare else evaluate)(csv.DictReader(f))
    report.update({"requested_start":str(a.start),"requested_end":str(a.end),"timezone":a.timezone,"latitude":a.latitude,"longitude":a.longitude})
    (out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
