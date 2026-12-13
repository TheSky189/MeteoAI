from fastapi.testclient import TestClient
from app.main import app

def test_baseline(monkeypatch):
    monkeypatch.delenv("METEOAI_MODEL_DIR",raising=False)
    response=TestClient(app).post("/api/v1/ai/correct",json={"station":"0200E","forecast_max":15,"forecast_min":5,"forecast_precipitation":0,"rain_probability":.2,"lead_days":2})
    assert response.status_code==200
    assert response.json()["kind"]=="baseline"
    assert response.json()["corrected"]==response.json()["baseline"]

def test_inverted():
    response=TestClient(app).post("/api/v1/ai/correct",json={"station":"0200E","forecast_max":5,"forecast_min":15,"forecast_precipitation":0,"rain_probability":.2,"lead_days":2})
    assert response.status_code==422
