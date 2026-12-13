"""Leakage-safe evaluation primitives for archived forecast runs."""
from datetime import datetime, timedelta
from math import isfinite

def validate_sample(issued_at: datetime, valid_at: datetime, feature_available_at: datetime):
    if any(t.utcoffset() is None for t in (issued_at, valid_at, feature_available_at)):
        raise ValueError("Timezone-aware timestamps required")
    if feature_available_at > issued_at or valid_at <= issued_at:
        raise ValueError("Invalid forecast chronology")

def temporal_split(rows, cutoff: datetime):
    """Training labels must precede cutoff; test forecasts must originate at/after it."""
    train, test = [], []
    for row in rows:
        validate_sample(row["issued_at"], row["valid_at"], row["feature_available_at"])
        if row["valid_at"] < cutoff:
            train.append(row)
        elif row["issued_at"] >= cutoff:
            test.append(row)
    return train, test

def mae(actual, predicted):
    if len(actual) != len(predicted) or not actual:
        raise ValueError("Nonempty equal-length arrays required")
    if not all(isfinite(x) for x in [*actual, *predicted]):
        raise ValueError("Non-finite data")
    return sum(abs(a-p) for a,p in zip(actual,predicted))/len(actual)

def brier(actual, probabilities):
    if len(actual) != len(probabilities) or not actual:
        raise ValueError("Nonempty equal-length arrays required")
    if any(a not in (0, 1) for a in actual) or any(not 0 <= p <= 1 for p in probabilities):
        raise ValueError("Invalid probabilities or labels")
    return sum((a-p)**2 for a,p in zip(actual,probabilities))/len(actual)
