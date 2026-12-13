from datetime import datetime, timezone
from pipeline.forecasts import parse_daily,save_forecasts
from pipeline.store import connect,save
from pipeline.observations import normalize
from ml.dataset import examples
import pytest

def payload():
    return {"timezone":"Europe/Madrid","daily":{"time":["2026-01-02"],
    "temperature_2m_max":[12],"temperature_2m_min":[5],"precipitation_sum":[0],
    "precipitation_probability_max":[20]}}

def test_snapshot_join(tmp_path):
    conn=connect(tmp_path/"weather.db")
    try:
        rows=parse_daily(payload(),"0200E",datetime(2026,1,1,12,tzinfo=timezone.utc))
        save_forecasts(conn,rows)
        save_forecasts(conn,rows)
        save(conn,[normalize({"fecha":"2026-01-02","indicativo":"0200E","tmax":"13","tmin":"4"})])
        result=list(examples(conn))
        assert len(result)==1
        assert result[0]["lead_days"]==1
        assert result[0]["rain_probability"]==0.2
        assert result[0]["observed_max"]==13
    finally:
        conn.close()

def test_same_day_excluded(tmp_path):
    conn=connect(tmp_path/"weather.db")
    try:
        save_forecasts(conn,parse_daily(payload(),"0200E",datetime(2026,1,1,23,30,tzinfo=timezone.utc)))
        save(conn,[normalize({"fecha":"2026-01-02","indicativo":"0200E"})])
        assert list(examples(conn))==[]
    finally:
        conn.close()

def test_invalid_probability():
    p=payload()
    p["daily"]["precipitation_probability_max"]=[110]
    with pytest.raises(ValueError):
        parse_daily(p,"0200E",datetime(2026,1,1,tzinfo=timezone.utc))
