from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from fastapi.testclient import TestClient
from app import main

def test_location_baseline(monkeypatch):
    for k,v in {"METEOAI_STATION_ID":"0200E","METEOAI_STATION_LATITUDE":"41.4","METEOAI_STATION_LONGITUDE":"2.1"}.items():
        monkeypatch.setenv(k,v)
    monkeypatch.delenv("METEOAI_MODEL_DIR",raising=False)
    now=datetime.now(timezone.utc)
    today=now.astimezone(ZoneInfo("Europe/Madrid")).date()
    async def forecast(*args):
        return {"retrieved_at":now.isoformat(),"data":{"timezone":"Europe/Madrid","daily":{"time":[str(today),str(today+timedelta(days=1))],"temperature_2m_max":[15,16],"temperature_2m_min":[5,6],"precipitation_sum":[0,1],"precipitation_probability_max":[10,20]}}}
    monkeypatch.setattr(main,"forecast",forecast)
    r=TestClient(main.app).get("/api/v1/ai/location?latitude=41.4&longitude=2.1")
    assert r.status_code==200
    assert r.json()["kind"]=="baseline"
    assert r.json()["valid_day"]==str(today+timedelta(days=1))
    assert TestClient(main.app).get("/api/v1/ai/location?latitude=41&longitude=2.1").status_code==404

def test_stale_snapshot():
    assert main.item_day_invalid("2025-01-02","2025-01-01T10:00:00+00:00","Europe/Madrid")
