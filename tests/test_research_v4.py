import os
from datetime import date,timedelta
import pytest
pytestmark=pytest.mark.skipif(os.getenv("TEST_ML")!="1",reason="ML integration")

def test_new_holdout_and_calibration():
    from ml.research_v4 import evaluate,seasonal,calibrators
    import numpy as np
    start=date(2024,1,1)
    rows=[dict(availability="retrospective_unverified",station="TEST",model="gfs",valid_day=str(start+timedelta(days=i)),lead_days=1,forecast_max=20+i%5,forecast_min=10+i%5,forecast_precipitation=i%3,observed_max=22+i%5,observed_min=11+i%5,observed_precipitation=i%3,observed_trace=0) for i in range(850)]
    with pytest.raises(ValueError):evaluate(rows,"2025-01-01")
    report=evaluate(rows)
    assert report["deployable"] is False
    assert {r["target"] for r in report["results"]}=={"max","min","rain"}
    for r in report["results"]:assert r["test_start"]>="2026-01-01"
    rain=next(r for r in report["results"] if r["target"]=="rain")
    assert set(rain["calibration_validation"])=={"none","isotonic","sigmoid"}
    assert 0<=rain["final"]<=1
    assert len(seasonal([(start,[1,2,3],0)])[0][1])==5
