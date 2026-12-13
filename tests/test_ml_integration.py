"""Exercise actual ML libraries on deterministic synthetic data, not forecast skill."""
import os
from datetime import datetime,timedelta,timezone
import pytest

pytestmark=pytest.mark.skipif(os.getenv("TEST_ML")!="1",reason="ML integration opt-in")

def rows():
    start=datetime(2025,1,1,tzinfo=timezone.utc)
    for i in range(120):
        d=start+timedelta(days=i)
        high=10+i%15
        wet=i%3==0
        yield dict(station="TEST",source="Open-Meteo",model="provider_default",
          valid_day=d.date().isoformat(),retrieved_at=(d-timedelta(days=1)).isoformat(),
          label_retrieved_at=(d+timedelta(days=2)).isoformat(),
          forecast_max=high,forecast_min=high-6,forecast_precipitation=2 if wet else 0,
          rain_probability=.75 if wet else .15,lead_days=1,
          observed_max=high+2,observed_min=high-5,observed_precipitation=2 if wet else 0,observed_trace=0)

def test_actual_regressors(tmp_path):
    import joblib
    from ml.training import train,factories
    report,model=train(list(rows()),"max")
    assert set(report["validation_mae"])==set(factories())
    assert report["selected"]!="baseline"
    assert report["holdout_corrected"]["mae"]<report["holdout_baseline"]["mae"]
    path=tmp_path/"model.joblib"
    joblib.dump(model,path)
    assert len(joblib.load(path).predict([[15,9,0,.15,1]]))==1

def test_actual_rain_calibration():
    from ml.rain import train_rain
    report,artifact=train_rain(list(rows()))
    assert 0<=report["corrected_brier"]<=1
    assert report["threshold_mm"]==.1
    if artifact is not None:
        model,calibration=artifact
        assert 0<=calibration.predict(model.predict_proba([[15,9,0,.15,1]])[:,1])[0]<=1
