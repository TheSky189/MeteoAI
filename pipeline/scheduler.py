"""Opt-in local worker; independent failures do not stop future cycles."""
import os
import subprocess
import sys
import time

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
    return result

def main():
    tasks=commands()
    interval=int(os.getenv("COLLECTION_INTERVAL_SECONDS","21600"))
    if interval<900:
        raise ValueError("Collection interval must be at least 900 seconds")
    while True:
        for task in tasks:
            print(f"Starting collection task: {task[2]}",flush=True)
            try:
                subprocess.run(task,check=True,timeout=3600)
                print(f"Completed collection task: {task[2]}",flush=True)
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
                print(f"Collection failed: {task[2]}",flush=True)
        time.sleep(interval)
if __name__=="__main__":
    main()
