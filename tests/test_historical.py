from datetime import datetime,timedelta,timezone
from ml.historical import aggregate

def test_dst_day():
    start=datetime(2025,3,29,23,tzinfo=timezone.utc)
    rows=[("0200E","gfs",(start+timedelta(hours=i)).isoformat(),1,10+i,1) for i in range(23)]
    result=list(aggregate(rows))
    assert len(result)==1
    assert result[0]["valid_day"]=="2025-03-30"
    assert result[0]["forecast_precipitation"]==23
    assert result[0]["availability"]=="retrospective_unverified"
    assert list(aggregate(rows[:-1]))==[]
