import os
from datetime import date,timedelta
import pytest

pytestmark=pytest.mark.skipif(os.getenv("TEST_ML")!="1",reason="ML integration")

def test_calibrated_protocol():
    from ml.research_calibrated import evaluate,radius,partitions
    rows=[]
    for i in range(260):
        rows.append(dict(availability="retrospective_unverified",station="TEST",model="gfs",valid_day=str(date(2024,1,1)+timedelta(days=i)),lead_days=1,forecast_max=20+i%5,forecast_min=10+i%5,forecast_precipitation=i%3,observed_max=22+i%5,observed_min=11+i%5,observed_precipitation=i%3,observed_trace=0))
    report=evaluate(rows)
    assert report["deployable"] is False
    assert {r["target"] for r in report["results"]}=={"max","min","rain"}
    for r in report["results"]:
        assert r["test_days"]==52
        if r["target"]=="rain":assert 0<=r["calibrated"]<=1
        else:assert 0<=r["interval_empirical_coverage"]<=1
    assert radius(range(20))==18
    sample=[(date(2024,1,1)+timedelta(days=i),[],0) for i in range(260)]
    for tr,te in partitions(sample,1):assert tr[-1][0]<te[0][0]-timedelta(days=8)
