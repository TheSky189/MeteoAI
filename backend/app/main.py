from datetime import datetime, timezone
import os
import httpx
from fastapi import FastAPI, HTTPException, Query

from .cache import key_for, cached, put

from .inference import router as ai_router

app = FastAPI(title="MeteoAI", version="0.3.0")
app.include_router(ai_router)
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

async def upstream(url: str, params: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or payload.get("error"):
                raise ValueError("Invalid upstream payload")
            return payload
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Weather provider unavailable") from exc

@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}

@app.get("/api/v1/cities")
async def cities(q: str = Query(min_length=2, max_length=100)):
    data = await upstream(GEOCODING_URL, {"name": q, "count": 10, "language": "es", "format": "json"})
    return {"results": data.get("results", [])}

@app.get("/api/v1/forecast")
async def forecast(latitude: float = Query(ge=-90, le=90),
                   longitude: float = Query(ge=-180, le=180),
                   days: int = Query(default=7, ge=1, le=14)):
    params = {
        "latitude": latitude, "longitude": longitude, "timezone": "auto",
        "forecast_days": days,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset,uv_index_max,wind_speed_10m_max"
    }
    key = key_for(params)
    hit = await cached(key)
    if hit is not None:
        return hit
    data = await upstream(FORECAST_URL, params)
    if not isinstance(data.get("daily"), dict) or not data["daily"].get("time"):
        raise HTTPException(502, "Incomplete weather data")
    result = {"source": "Open-Meteo", "kind": "numerical_forecast",
            "retrieved_at": datetime.now(timezone.utc).isoformat(), "data": data}

    await put(key, result)
    return result
