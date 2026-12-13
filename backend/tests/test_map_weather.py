import httpx
from fastapi.testclient import TestClient
from app.main import app
from app import map_weather

def test_grid(monkeypatch):
    monkeypatch.delenv("REDIS_URL",raising=False)
    original=httpx.AsyncClient
    def handler(request):
        assert len(request.url.params["latitude"].split(","))==9
        return httpx.Response(200,json=[{"current":{"temperature_2m":12,"precipitation":0,"wind_speed_10m":10}}]*9)
    monkeypatch.setattr(map_weather.httpx,"AsyncClient",lambda **kw:original(transport=httpx.MockTransport(handler),**kw))
    response=TestClient(app).get("/api/v1/map-weather?latitude=41.4&longitude=2.1")
    assert response.status_code==200
    assert len(response.json()["points"])==9

def test_bad_latitude():
    assert TestClient(app).get("/api/v1/map-weather?latitude=89&longitude=2").status_code==422

def test_unconfigured_location(monkeypatch):
    monkeypatch.delenv("METEOAI_STATION_ID",raising=False)
    assert TestClient(app).get("/api/v1/ai/location?latitude=41.4&longitude=2").status_code==404
