from datetime import datetime,timezone
from pipeline.store import connect,save
from pipeline.observations import normalize
from pipeline.forecasts import save_forecasts
from pipeline.shadow import record,evaluate

class Candidate:
    def predict(self,x):return [-1]

def test_shadow_is_paired_and_no_replay(tmp_path):
    conn=connect(tmp_path/"weather.db")
    row=dict(station="TEST",valid_day="2025-01-03",timezone="Europe/Madrid",source="Open-Meteo",model="provider_default",temp_max=14,temp_min=5,precipitation=0,rain_probability=.2,retrieved_at="2025-01-02T08:00:00+00:00")
    save_forecasts(conn,[row])
    created=datetime(2025,1,1,tzinfo=timezone.utc)
    candidate=("v1",created,{"max":({"station":"TEST","source":"Open-Meteo","model":"provider_default","holdout_end":"2024-12-31"},Candidate())})
    now=datetime(2025,1,2,8,1,tzinfo=timezone.utc)
    assert record(conn,[row],candidate,now)==1
    assert record(conn,[row],candidate,datetime(2025,1,2,10,tzinfo=timezone.utc))==0
    record(conn,[row],candidate,now)
    assert conn.execute("SELECT count(*) FROM shadow_predictions").fetchone()[0]==1
    save(conn,[normalize({"fecha":"2025-01-03","indicativo":"TEST","tmax":"12","tmin":"4","prec":"0"})])
    conn.execute("UPDATE observations SET retrieved_at='2025-01-04T10:00:00+00:00'")
    assert evaluate(conn,datetime(2025,1,4,9,tzinfo=timezone.utc))==[]
    result=evaluate(conn,datetime(2025,1,5,tzinfo=timezone.utc))
    assert len(result)==1
    assert result[0]["baseline"]==2 and result[0]["shadow"]==1 and result[0]["count"]==1
    conn.close()
