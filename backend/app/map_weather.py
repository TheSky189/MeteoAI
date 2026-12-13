"""Bounded local forecast grid (not radar or spatial interpolation)."""
import asyncio
from fastapi import APIRouter,Query
from .cache import cached,put,key_for
import httpx
router=APIRouter(prefix="/api/v1",tags=["Map"])

@router.get("/map-weather")
async def map_weather(latitude:float=Query(ge=-85,le=85),longitude:float=Query(ge=-180,le=180)):
    lat=round(latitude,1);lon=round(longitude,1)
    key=key_for({"map_grid":1,"lat":lat,"lon":lon})
    hit=await cached(key)
    if hit is not None:return hit
    coords=[(max(-85,min(85,lat+a)),((lon+b+180)%360)-180) for a in (-.4,0,.4) for b in (-.4,0,.4)]
    from fastapi import HTTPException
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response=await client.get("https://api.open-meteo.com/v1/forecast",params={"latitude":",".join(str(a) for a,b in coords),"longitude":",".join(str(b) for a,b in coords),"current":"temperature_2m,precipitation,wind_speed_10m","forecast_days":1})
            response.raise_for_status()
            payload=response.json()
        if not isinstance(payload,list) or len(payload)!=len(coords):raise ValueError()
        points=[{"latitude":a,"longitude":b,"temperature":v["current"].get("temperature_2m"),"rain":v["current"].get("precipitation"),"wind":v["current"].get("wind_speed_10m")} for (a,b),v in zip(coords,payload)]
    except (httpx.HTTPError,ValueError,KeyError,TypeError,AttributeError):
        raise HTTPException(502,"Map forecast unavailable") from None
    result={"source":"Open-Meteo","kind":"numerical_grid","points":points}
    await put(key,result)
    return result
