"""Probability calibration with chronological validation and untouched holdout."""
from .training import prepare,folds

def train_rain(rows):
    from sklearn.linear_model import LogisticRegression
    from sklearn.isotonic import IsotonicRegression
    from sklearn.metrics import brier_score_loss
    cleaned=[]
    for row in rows:
        try:
            rain=float(row["observed_precipitation"])
            if rain<0 or not __import__("math").isfinite(rain):
                continue
            if str(row.get("observed_trace","0")).lower() in ("1","true"):
                continue
            # Explicit wet-day threshold: at least 0.1 mm.
            item=dict(row,observed_max=int(rain>=.1))
            cleaned.append(item)
        except (ValueError,TypeError,KeyError):
            continue
    data=prepare(cleaned,"max")
    if len({(r["station"],r["source"],r["model"]) for r in data})!=1:
        raise ValueError("One station/provider/model required")
    data=[r for r in data if 0<=r["x"][3]<=1]
    splits=list(folds(data))
    train,test=splits[-1]
    # Calibration uses out-of-fold predictions from the earlier validation blocks.
    probs,labels=[],[]
    for tr,va in splits[:-1]:
        if len({r["y"] for r in tr})<2:
            raise ValueError("Insufficient rain classes")
        model=LogisticRegression(max_iter=1000).fit([r["x"] for r in tr],[r["y"] for r in tr])
        pairs=[(p,r["y"]) for p,r in zip(model.predict_proba([r["x"] for r in va])[:,1],va) if r["available"]<min(t["stamp"] for t in test)]
        probs.extend(p for p,y in pairs)
        labels.extend(y for p,y in pairs)
    if len(set(labels))<2 or len({r["y"] for r in train})<2:
        raise ValueError("Insufficient calibration classes")
    calibration=IsotonicRegression(out_of_bounds="clip").fit(probs,labels)
    model=LogisticRegression(max_iter=1000).fit([r["x"] for r in train],[r["y"] for r in train])
    actual=[r["y"] for r in test]
    baseline=brier_score_loss(actual,[r["x"][3] for r in test])
    corrected=brier_score_loss(actual,calibration.predict(model.predict_proba([r["x"] for r in test])[:,1]))
    report={"target":"rain","threshold_mm":.1,"baseline_brier":float(baseline),"corrected_brier":float(corrected),"selected":"calibrated_logistic" if corrected<baseline else "baseline","station":data[0]["station"],"source":data[0]["source"],"model":data[0]["model"],"count":len(test),"holdout_end":str(max(r["day"] for r in test))}
    return report, (model,calibration) if corrected<baseline else None
