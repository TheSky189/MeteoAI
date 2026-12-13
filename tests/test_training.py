from datetime import datetime,timedelta,timezone
import pytest
from ml.training import prepare,folds,train

def sample(n=120):
    base=datetime(2025,1,1,tzinfo=timezone.utc)
    for i in range(n):
        day=base+timedelta(days=i)
        yield dict(station="0200E",source="Open-Meteo",model="provider_default",
          valid_day=day.date().isoformat(),retrieved_at=(day-timedelta(days=1)).isoformat(),
          label_retrieved_at=(day+timedelta(days=2)).isoformat(),
          forecast_max=10,forecast_min=5,forecast_precipitation=0,rain_probability=.1,
          lead_days=1,observed_max=12,observed_min=6)

class Mean:
    def fit(self,x,y):
        self.mean=sum(y)/len(y)
    def predict(self,x):
        return [self.mean]*len(x)

def test_chronological():
    data=prepare(list(sample()),"max")
    for tr,te in folds(data):
        assert max(r["available"] for r in tr)<min(r["stamp"] for r in te)
        assert max(r["day"] for r in tr)<min(r["day"] for r in te)

def test_correction():
    report,model=train(list(sample()),"max",{"mean":Mean})
    assert report["selected"]=="mean"
    assert report["holdout_baseline"]["mae"]==2
    assert report["holdout_corrected"]["mae"]==0
    assert model is not None

def test_insufficient_data():
    with pytest.raises(ValueError):
        train(list(sample(10)),"max",{"mean":Mean})

def test_deduplicate():
    rows=list(sample(1))
    assert len(prepare(rows+rows,"max"))==1
