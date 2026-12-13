"""Retrospective multi-model benchmark; never produces deployable artifacts."""
from collections import defaultdict
from datetime import date,timedelta
from math import isfinite
import numpy as np

def groups(rows,target):
    result=defaultdict(dict)
    for r in rows:
        try:
            if r["availability"]!="retrospective_unverified":continue
            day=date.fromisoformat(r["valid_day"])
            lead=int(r["lead_days"])
            x=[float(r[k]) for k in ("forecast_max","forecast_min","forecast_precipitation")]
            actual=float(r["observed_"+("precipitation" if target=="rain" else target)])
            if not all(isfinite(v) for v in x+[actual]) or lead not in range(1,8) or x[0]<x[1] or x[2]<0:continue
            if target=="rain":
                if actual<0 or str(r.get("observed_trace","")).lower() in ("1","true"):continue
                actual=int(actual>=.1)
            key=(r["station"],r["model"],lead)
            item=(day,x,actual)
            if day in result[key] and result[key][day]!=item:
                raise RuntimeError("Conflicting duplicate day")
            result[key][day]=item
        except (ValueError,TypeError,KeyError):continue
    return {key:sorted(items.values()) for key,items in result.items()}

def splits(rows,lead):
    if len(rows)<120:raise ValueError("At least 120 complete days required")
    n=len(rows)
    for a,b in ((.5,.65),(.65,.8),(.8,1)):
        start=int(n*a);end=int(n*b)
        test=rows[start:end]
        cutoff=test[0][0]-timedelta(days=lead+7)
        train=[r for r in rows[:start] if r[0]<cutoff]
        if len(train)<45 or len(test)<10:raise ValueError("Insufficient split")
        yield train,test

def factories(rain):
    from sklearn.ensemble import RandomForestRegressor,RandomForestClassifier
    from xgboost import XGBRegressor,XGBClassifier
    from lightgbm import LGBMRegressor,LGBMClassifier
    classes=(RandomForestClassifier,XGBClassifier,LGBMClassifier) if rain else (RandomForestRegressor,XGBRegressor,LGBMRegressor)
    return {
      "random_forest":lambda:classes[0](n_estimators=100,min_samples_leaf=5,random_state=42,n_jobs=2),
      "xgboost":lambda:classes[1](n_estimators=100,max_depth=3,learning_rate=.05,random_state=42,n_jobs=2),
      "lightgbm":lambda:classes[2](n_estimators=100,num_leaves=15,learning_rate=.05,random_state=42,n_jobs=2,verbosity=-1)}

def predictions(name,factory,tr,te,target):
    x=np.array([r[1] for r in tr]); y=np.array([r[2] for r in tr])
    z=np.array([r[1] for r in te])
    if target=="rain":
        if name=="climatology":return np.full(len(te),y.mean())
        if len(set(y))<2:raise ValueError("Missing training class")
        return factory().fit(x,y).predict_proba(z)[:,1]
    col=0 if target=="max" else 1
    base=z[:,col];residual=y-x[:,col]
    if name=="bias":return base+residual.mean()
    return base+factory().fit(x,residual).predict(z)

def loss(te,p,target):
    y=np.array([r[2] for r in te])
    return float(np.mean((y-p)**2 if target=="rain" else np.abs(y-p)))

def evaluate(rows):
    rows=list(rows);results=[];skipped=[]
    for target in ("max","min","rain"):
        for (station,model,lead),records in groups(rows,target).items():
            try:
                folds=list(splits(records,lead))
                simple="climatology" if target=="rain" else "bias"
                candidates={simple:None,**factories(target=="rain")}
                validation={name:float(np.mean([loss(te,predictions(name,f,tr,te,target),target) for tr,te in folds[:-1]])) for name,f in candidates.items()}
                winner=min(validation,key=validation.get)
                tr,te=folds[-1]
                holdout={name:loss(te,predictions(name,f,tr,te,target),target) for name,f in candidates.items()}
                if target!="rain":
                    holdout["numerical"]=loss(te,np.array([r[1][0 if target=="max" else 1] for r in te]),target)
                else:
                    holdout["deterministic_wet"]=loss(te,np.array([int(r[1][2]>=.1) for r in te]),target)
                results.append(dict(station=station,model=model,lead_days=lead,target=target,metric="brier" if target=="rain" else "mae",validation=validation,selected=winner,holdout=holdout,train_days=len(tr),test_days=len(te),test_start=str(te[0][0]),test_end=str(te[-1][0])))
            except ValueError as exc:
                skipped.append(dict(station=station,model=model,lead_days=lead,target=target,reason=str(exc)))
    if not results:raise ValueError("No eligible retrospective groups")
    return {"schema_version":2,"kind":"retrospective_unverified","deployable":False,"results":results,"skipped":skipped,"rain_threshold_mm":.1,"rain_note":"Uncalibrated classifier probabilities; archive lacks provider probability. Compare climatology and deterministic wet-day baseline."}
