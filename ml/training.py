"""Chronological model selection for daily temperature correction."""
from datetime import datetime
import math

FEATURES=("forecast_max","forecast_min","forecast_precipitation","rain_probability","lead_days")
TARGETS={"max":("forecast_max","observed_max"),"min":("forecast_min","observed_min")}

def prepare(rows,target):
    baseline,label=TARGETS[target]
    selected={}
    for row in rows:
        try:
            day=datetime.fromisoformat(row["valid_day"]).date()
            stamp=datetime.fromisoformat(row["retrieved_at"])
            available=datetime.fromisoformat(row["label_retrieved_at"])
            if stamp.utcoffset() is None or available.utcoffset() is None or available<=stamp:
                continue
            x=[float(row[k]) for k in FEATURES]
            y=float(row[label])
            if not all(math.isfinite(v) for v in x+[y]) or x[-1] not in range(1,8):
                continue
            key=(row["station"],day,int(x[-1]),row["source"],row["model"])
            item=dict(day=day,stamp=stamp,available=available,x=x,y=y,baseline=float(row[baseline]),station=row["station"],source=row["source"],model=row["model"])
            if key not in selected or stamp>selected[key]["stamp"]:
                selected[key]=item
        except (ValueError,TypeError,KeyError):
            continue
    return sorted(selected.values(),key=lambda r:r["day"])

def folds(rows,n=3,min_train_days=60):
    from datetime import datetime,timezone
    days=sorted({r["day"] for r in rows})
    if len(days)<min_train_days+n*7:
        raise ValueError("Insufficient independent observation days")
    size=(len(days)-min_train_days)//n
    for i in range(n):
        start=min_train_days+i*size
        end=len(days) if i==n-1 else start+size
        cutoff=datetime.combine(days[start],datetime.min.time(),timezone.utc)
        test=[r for r in rows if days[start]<=r["day"]<=days[end-1]]
        # Earliest forecast retrieval defines the true information boundary.
        cutoff=min(cutoff,min(r["stamp"] for r in test))
        train=[r for r in rows if r["day"]<days[start] and r["available"]<cutoff and r["stamp"]<cutoff]
        if len({r["day"] for r in train})<30:
            raise ValueError("Insufficient labels available at forecast cutoff")
        yield train,test

def factories():
    from sklearn.ensemble import RandomForestRegressor
    from xgboost import XGBRegressor
    from lightgbm import LGBMRegressor
    return {
        "random_forest":lambda:RandomForestRegressor(n_estimators=150,min_samples_leaf=5,random_state=42,n_jobs=2),
        "xgboost":lambda:XGBRegressor(n_estimators=150,max_depth=3,learning_rate=.05,random_state=42,n_jobs=2),
        "lightgbm":lambda:LGBMRegressor(n_estimators=150,num_leaves=15,learning_rate=.05,random_state=42,n_jobs=2,verbosity=-1),
    }

def fit_model(factory,rows):
    model=factory()
    model.fit([r["x"] for r in rows],[r["y"]-r["baseline"] for r in rows])
    return model

def score(rows,model=None):
    pred=[r["baseline"] for r in rows]
    if model is not None:
        pred=[p+float(e) for p,e in zip(pred,model.predict([r["x"] for r in rows]))]
    errors=[abs(r["y"]-p) for r,p in zip(rows,pred)]
    groups={}
    for r,e in zip(rows,errors):
        groups.setdefault(int(r["x"][-1]),[]).append(e)
    return {"mae":sum(errors)/len(errors),"count":len(errors),"by_lead":{str(k):sum(v)/len(v) for k,v in groups.items()}}

def train(rows,target,models=None):
    data=prepare(rows,target)
    if len({(r["station"],r["source"],r["model"]) for r in data})!=1:
        raise ValueError("Train one station and provider/model at a time")
    splits=list(folds(data))
    models=models or factories()
    # Reserve final fold for independent model acceptance, not selection.
    validation=splits[:-1]
    scores={}
    for name,factory in models.items():
        scores[name]=sum(score(test,fit_model(factory,tr))["mae"] for tr,test in validation)/len(validation)
    winner=min(scores,key=scores.get)
    tr,test=splits[-1]
    candidate=fit_model(models[winner],tr)
    baseline=score(test)
    corrected=score(test,candidate)
    accepted=corrected["mae"]<baseline["mae"]
    report={"target":target,"candidate":winner,"selected":winner if accepted else "baseline","validation_mae":scores,"holdout_baseline":baseline,"holdout_corrected":corrected,"holdout_start":str(test[0]["day"]),"holdout_end":str(test[-1]["day"]),"station":data[0]["station"],"source":data[0]["source"],"model":data[0]["model"],"features":list(FEATURES)}
    return report,candidate if accepted else None
