from datetime import datetime, timedelta, timezone
import pytest
from ml.evaluation import mae, brier, temporal_split, validate_sample

def test_metrics():
    assert mae([1, 3], [2, 4]) == 1
    assert brier([0, 1], [0, 1]) == 0

def test_leakage():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError):
        validate_sample(t, t+timedelta(days=1), t+timedelta(hours=1))

def test_temporal_split():
    t = datetime(2026, 1, 5, tzinfo=timezone.utc)
    def row(i, v):
        return {"issued_at": t+timedelta(days=i), "valid_at": t+timedelta(days=v), "feature_available_at": t+timedelta(days=i)}
    train, test = temporal_split([row(-3,-2),row(-1,1),row(0,1)], t)
    assert len(train) == len(test) == 1

def test_invalid_metrics():
    with pytest.raises(ValueError):
        mae([], [])
    with pytest.raises(ValueError):
        brier([1], [1.5])
