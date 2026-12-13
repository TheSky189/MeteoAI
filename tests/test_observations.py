from datetime import date
import pytest
import httpx
from pipeline.observations import normalize
from pipeline.aemet import ranges, fetch
from pipeline.store import connect, save, latest

def sample(**changes):
    return dict(fecha="2026-01-01", indicativo="0200E", tmin="5,2", tmax="12,1", tmed="8", prec="Ip", hrMedia="80", **changes)

def test_trace():
    row=normalize(sample())
    assert row["temp_min"] == 5.2
    assert row["precipitation"] is None
    assert row["precipitation_trace"]

def test_bad_temperature():
    row=sample()
    row["tmax"]="1"
    with pytest.raises(ValueError):
        normalize(row)

def test_ranges():
    result=list(ranges(date(2026,1,1),date(2026,2,1)))
    assert result==[(date(2026,1,1),date(2026,1,28)),(date(2026,1,29),date(2026,2,1))]

def test_upsert(tmp_path):
    conn=connect(tmp_path/"weather.db")
    try:
        row=normalize(sample())
        save(conn,[row])
        save(conn,[dict(row,temp_min=6)])
        assert latest(conn,"0200E")=="2026-01-01"
        assert conn.execute("SELECT count(*),temp_min FROM observations").fetchone()==(1,6)
    finally:
        conn.close()

def test_fetch():
    def handler(request):
        if request.url.path.startswith("/opendata/api/"):
            return httpx.Response(200,json={"estado":200,"datos":"https://opendata.aemet.es/data/test"})
        assert "api_key" not in request.url.params
        return httpx.Response(200,json=[sample()])
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert len(fetch(client,"0200E",date(2026,1,1),date(2026,1,1),"test"))==1

def test_reject_foreign_url():
    def handler(request):
        return httpx.Response(200,json={"datos":"https://example.com/data"})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(RuntimeError):
            fetch(client,"0200E",date(2026,1,1),date(2026,1,1),"test")
