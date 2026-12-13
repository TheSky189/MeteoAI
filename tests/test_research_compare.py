import os
from datetime import date,timedelta
import pytest

@pytest.mark.skipif(os.getenv("TEST_ML")!="1",reason="ML integration")
def test_compare():
    from ml.research_compare import evaluate
    rows=[]
    for i in range(180):
        rows.append(dict(availability="retrospective_unverified",station="TEST",model="gfs",valid_day=str(date(2024,1,1)+timedelta(days=i)),lead_days=1,forecast_max=20+i%5,forecast_min=10+i%5,forecast_precipitation=i%3,observed_max=22+i%5,observed_min=11+i%5,observed_precipitation=i%3,observed_trace=0))
    report=evaluate(rows)
    assert report["deployable"] is False
    assert {r["target"] for r in report["results"]}=={"max","min","rain"}
    for r in report["results"]:
        assert {"random_forest","xgboost","lightgbm"}<=set(r["validation"])
        assert r["test_days"]==36
