from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.public_guard import PublicGuard

def test_budget_and_private_route():
    app=FastAPI()
    @app.get("/api/v1/forecast")
    def forecast():return {"ok":True}
    @app.get("/api/v1/map-weather")
    def grid():return {"ok":True}
    @app.get("/health")
    def health():return {"ok":True}
    t=[0]
    app.add_middleware(PublicGuard,rate=10,clock=lambda:t[0])
    with TestClient(app) as c:
        assert c.get("/docs").status_code==404
        assert c.post("/api/v1/ai/correct").status_code==404
        assert c.get("/api/v1/map-weather").status_code==200
        assert c.get("/api/v1/forecast").status_code==200
        assert c.get("/api/v1/forecast").status_code==429
        assert c.get("/health").status_code==200
        t[0]=61
        assert c.get("/api/v1/forecast").status_code==200
