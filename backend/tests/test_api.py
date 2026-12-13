from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_invalid_coordinates():
    assert client.get("/api/v1/forecast?latitude=91&longitude=2").status_code == 422

def test_invalid_horizon():
    assert client.get("/api/v1/forecast?latitude=41&longitude=2&days=15").status_code == 422

def test_forecast(monkeypatch):
    async def fake(url, params):
        assert params["forecast_days"] == 7
        return {"daily": {"time": ["2026-01-01"]}}
    monkeypatch.setattr(main, "upstream", fake)
    response = client.get("/api/v1/forecast?latitude=41&longitude=2")
    assert response.status_code == 200
    assert response.json()["kind"] == "numerical_forecast"

def test_incomplete(monkeypatch):
    async def fake(url, params):
        return {}
    monkeypatch.setattr(main, "upstream", fake)
    assert client.get("/api/v1/forecast?latitude=41&longitude=2").status_code == 502

def test_city_search(monkeypatch):
    async def fake(url, params):
        return {"results": [{"name": "Barcelona"}]}
    monkeypatch.setattr(main, "upstream", fake)
    assert client.get("/api/v1/cities?q=Barcelona").json()["results"][0]["name"] == "Barcelona"
