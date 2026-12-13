"""Normalize AEMET daily observations without inventing missing values."""
from datetime import date
from math import isfinite

def number(value):
    if value is None or value in ("", "Ip", "Acum"):
        return None
    try:
        v = float(str(value).replace(",", "."))
        return v if isfinite(v) else None
    except (ValueError, TypeError):
        return None

def normalize(raw):
    day = date.fromisoformat(raw["fecha"])
    station = str(raw["indicativo"]).strip()
    if not station:
        raise ValueError("Missing station")
    low, high, mean = (number(raw.get(k)) for k in ("tmin", "tmax", "tmed"))
    rain, humidity = (number(raw.get(k)) for k in ("prec", "hrMedia"))
    if any(v is not None and not -90 <= v <= 60 for v in (low, high, mean)):
        raise ValueError("Invalid temperature")
    if low is not None and high is not None and low > high:
        raise ValueError("Inverted temperatures")
    if mean is not None and ((low is not None and mean < low) or (high is not None and mean > high)):
        raise ValueError("Invalid mean temperature")
    if rain is not None and rain < 0:
        raise ValueError("Negative precipitation")
    if humidity is not None and not 0 <= humidity <= 100:
        raise ValueError("Invalid humidity")
    return dict(station=station, day=day.isoformat(), temp_min=low, temp_max=high,
                temp_mean=mean, precipitation=rain, humidity=humidity,
                precipitation_trace=raw.get("prec") == "Ip", source="AEMET")
