from datetime import datetime,timezone
from pipeline.store import connect,save
from pipeline.observations import normalize
from pipeline.forecasts import save_forecasts
from pipeline.prospective import evaluate

def test_prospective(tmp_path):
    conn=connect(tmp_path/"data.db")
    save(conn,[normalize({"fecha":"2025-01-03","indicativo":"TEST","tmax":"12","tmin":"4","prec":"0"})])
    conn.execute("UPDATE observations SET retrieved_at='2025-01-04T10:00:00+00:00'")
    base=dict(station="TEST",valid_day="2025-01-03",timezone="Europe/Madrid",source="Open-Meteo",model="provider_default",temp_max=14,temp_min=5,precipitation=0,rain_probability=.2)
    save_forecasts(conn,[dict(base,retrieved_at="2025-01-02T08:00:00+00:00"),dict(base,retrieved_at="2025-01-02T12:00:00+00:00",temp_max=13),dict(base,retrieved_at="2025-01-03T08:00:00+00:00")])
    early=evaluate(conn,datetime(2025,1,4,9,tzinfo=timezone.utc))
    assert early["results"]==[]
    report=evaluate(conn,datetime(2025,1,5,tzinfo=timezone.utc))
    by_target={r["target"]:r for r in report["results"]}
    assert by_target["max"]["score"]==1 and by_target["max"]["count"]==1
    assert by_target["min"]["score"]==1
    assert abs(by_target["rain"]["score"]-.04)<1e-8
    conn.close()
