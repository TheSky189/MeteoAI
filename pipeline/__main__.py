import argparse
import os
from datetime import date,timedelta
from contextlib import closing
import httpx
from .aemet import fetch,ranges,RequestPolicy,AemetError
from .store import connect,save

def missing_ranges(conn,station,start,end):
    existing={r[0] for r in conn.execute("SELECT day FROM observations WHERE station=? AND day BETWEEN ? AND ?",(station,start.isoformat(),end.isoformat()))}
    first=None
    day=start
    while day<=end:
        if day.isoformat() not in existing:
            if first is None:first=day
        elif first is not None:
            yield from ranges(first,day-timedelta(days=1))
            first=None
        day+=timedelta(days=1)
    if first is not None:yield from ranges(first,end)

def planned_batches(conn,station,start,end,limit):
    # Reserve the recent seven-day refresh even when older dates are missing.
    recent=max(start,end-timedelta(days=6))
    result=list(ranges(recent,end))
    if recent>start:
        for batch in missing_ranges(conn,station,start,recent-timedelta(days=1)):
            if len(result)>=limit:break
            result.append(batch)
    return result

def main():
    parser=argparse.ArgumentParser(description="Ingest AEMET daily observations")
    parser.add_argument("--station",default="0200E")
    parser.add_argument("--start",type=date.fromisoformat)
    parser.add_argument("--end",type=date.fromisoformat,default=date.today()-timedelta(days=1))
    parser.add_argument("--db",default="data/weather.sqlite3")
    parser.add_argument("--max-batches",type=int,default=int(os.getenv("AEMET_MAX_BATCHES","24")))
    args=parser.parse_args()
    key=os.getenv("AEMET_API_KEY")
    if not key:parser.error("Set AEMET_API_KEY in the environment")
    if args.end>=date.today() or args.max_batches<1:parser.error("Invalid end or batch limit")
    start=args.start or date.fromisoformat(os.getenv("AEMET_HISTORY_START","2022-01-01"))
    if start>args.end:parser.error("Start after end")
    policy=RequestPolicy()
    failed=False
    with closing(connect(args.db)) as conn,httpx.Client(timeout=45,follow_redirects=False) as client:
        batches=planned_batches(conn,args.station,start,args.end,args.max_batches) if args.start is None else list(ranges(start,args.end))[:args.max_batches]
        for first,final in batches:
            try:
                rows=fetch(client,args.station,first,final,key,policy)
                print(f"{first} - {final}: {save(conn,rows)} observations",flush=True)
            except AemetError as error:
                failed=True
                print(f"{first} - {final}: {error}",flush=True)
                # Do not hammer an unavailable or rate-limited service.
                if error.status in (401,403,429) or error.reason in ("network or timeout failure","transient upstream failure","transient API failure","Retry-After exceeds cycle wait budget"):break
    if failed:raise SystemExit(1)

if __name__=="__main__":main()
