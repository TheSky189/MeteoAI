import argparse
from contextlib import closing
import httpx
from .store import connect
from .forecasts import capture, save_forecasts

def main():
    p=argparse.ArgumentParser(description="Archive a live numerical forecast snapshot")
    p.add_argument("--station", required=True)
    p.add_argument("--latitude",required=True,type=float)
    p.add_argument("--longitude",required=True,type=float)
    p.add_argument("--db",default="data/weather.sqlite3")
    args=p.parse_args()
    with closing(connect(args.db)) as conn, httpx.Client(timeout=30) as client:
        rows=capture(client,args.station,args.latitude,args.longitude)
        save_forecasts(conn,rows)
        print(f"Captured {len(rows)} daily forecasts")
if __name__=="__main__":
    main()
