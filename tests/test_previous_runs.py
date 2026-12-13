from datetime import date
from pipeline.previous_runs import parse,save,download
from pipeline.store import connect
import httpx
import pytest

def payload():
    return {"utc_offset_seconds":0,"hourly":{"time":["2025-01-01T00:00"],"temperature_2m_previous_day1":[10],"precipitation_previous_day1":[None]}}

def test_download(tmp_path):
    def handler(request):
        assert request.url.params["timezone"]=="GMT"
        return httpx.Response(200,json=payload())
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        rows=download(client,"0200E",41,2,date(2025,1,1),date(2025,1,1),leads=(1,))
    conn=connect(tmp_path/"data.db")
    try:
        save(conn,rows)
        save(conn,rows)
        assert conn.execute("SELECT count(*),precipitation FROM historical_hourly").fetchone()==(1,None)
    finally:
        conn.close()

def test_bad_rain():
    p=payload()
    p["hourly"]["precipitation_previous_day1"]=[-1]
    with pytest.raises(ValueError):
        parse(p,"0200E","gfs",(1,))
