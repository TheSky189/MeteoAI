from datetime import datetime, timezone
import os
import httpx
from fastapi import FastAPI, HTTPException, Query

from .cache import key_for, cached, put

from .inference import router as ai_router

public_mode=os.getenv("METEOAI_PUBLIC_MODE")=="1"
app = FastAPI(title="MeteoAI", version="1.0.0-beta.2",docs_url=None if public_mode else "/docs",redoc_url=None if public_mode else "/redoc",openapi_url=None if public_mode else "/openapi.json")
if public_mode:
    from .public_guard import PublicGuard
    app.add_middleware(PublicGuard)
app.include_router(ai_router)
from .map_weather import router as map_router
app.include_router(map_router)
if not public_mode:
    from .monitor import router as monitor_router
    app.include_router(monitor_router)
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

@app.get("/api/v1/ai/location")
async def location_ai(latitude:float=Query(ge=-90,le=90),longitude:float=Query(ge=-180,le=180)):
    from .inference import Input,correct
    from starlette.concurrency import run_in_threadpool
    try:
        station=os.environ["METEOAI_STATION_ID"]
        lat=float(os.environ["METEOAI_STATION_LATITUDE"])
        lon=float(os.environ["METEOAI_STATION_LONGITUDE"])
        if not station or not -90<=lat<=90 or not -180<=lon<=180 or abs(latitude-lat)>.01 or abs(longitude-lon)>.01:
            raise ValueError()
    except (KeyError,ValueError):
        raise HTTPException(404,"No configured station") from None
    response=await forecast(lat,lon,7)
    d=response["data"]["daily"]
    try:
        if len(d["time"])<2 or item_day_invalid(d["time"][1],response["retrieved_at"],response["data"]["timezone"]):
            raise ValueError("Stale forecast")
        item=Input(station=station,forecast_max=d["temperature_2m_max"][1],forecast_min=d["temperature_2m_min"][1],forecast_precipitation=d["precipitation_sum"][1],rain_probability=d["precipitation_probability_max"][1]/100,lead_days=1)
    except (KeyError,IndexError,TypeError,ValueError):
        raise HTTPException(502,"Incomplete model input") from None
    result=await run_in_threadpool(correct,item)
    return {**result,"station":station,"valid_day":d["time"][1],"lead_days":1,"retrieved_at":response["retrieved_at"]}

def item_day_invalid(day, retrieved_at, zone):
    from datetime import date,timedelta
    from zoneinfo import ZoneInfo
    try:
        # Cached snapshots crossing local midnight must not masquerade as tomorrow.
        retrieved=datetime.fromisoformat(retrieved_at).astimezone(ZoneInfo(zone)).date()
        today=datetime.now(timezone.utc).astimezone(ZoneInfo(zone)).date()
        return retrieved!=today or date.fromisoformat(day)!=today+timedelta(days=1)
    except (ValueError,TypeError,KeyError):
        return True
