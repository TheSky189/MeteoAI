"""Retrospective protocol with a new, explicit date boundary and nested calibration."""
from datetime import date,timedelta
from math import sin,cos,pi
import numpy as np
from .research_compare import groups,factories,predictions,loss
from .research_calibrated import radius

def seasonal(rows):
    return [(d,x+[sin(2*pi*(d.timetuple().tm_yday-1)/365.2425),cos(2*pi*(d.timetuple().tm_yday-1)/365.2425)],y) for d,x,y in rows]

def blocks(rows,lead,holdout):
    gap=timedelta(days=lead+7)
    before=[r for r in rows if r[0]<holdout-gap]
    te=[r for r in rows if r[0]>=holdout]
    n=len(before)
    if n<300 or len(te)<60:raise ValueError("Require 300 development and 60 new holdout days")
    def segment(a,b):return before[int(a*n):int(b*n)]
    def prior(s):return [r for r in before if r[0]<s[0][0]-gap]
    v1=segment(.40,.50);v2=segment(.50,.60)
    fit=segment(.60,.78);choose=segment(.78,1)
    fit=[r for r in fit if r[0]<choose[0][0]-gap]
    if min(len(fit),len(choose))<30:raise ValueError("Insufficient calibration days after embargo")
    return [(prior(v1),v1),(prior(v2),v2)],prior(fit),fit,choose,te

def calibrators(p,y):
    from sklearn.isotonic import IsotonicRegression
    from sklearn.linear_model import LogisticRegression
    def logit(v):
        v=np.clip(np.asarray(v),1e-5,1-1e-5)
        return np.log(v/(1-v)).reshape(-1,1)
    result={"none":lambda v:np.asarray(v)}
    if len(set(y))>=2:
        iso=IsotonicRegression(out_of_bounds="clip").fit(p,y)
        sigmoid=LogisticRegression(C=1.0,random_state=42).fit(logit(p),y)
        result["isotonic"]=lambda v:iso.predict(v)
        result["sigmoid"]=lambda v:sigmoid.predict_proba(logit(v))[:,1]
    return result

def evaluate(rows,holdout_start="2026-01-01"):
    boundary=date.fromisoformat(holdout_start)
    if boundary<=date(2025,12,31):raise ValueError("Holdout must exclude previously reviewed 2025 dates")
    rows=list(rows);results=[];skipped=[]
    for target in ("max","min","rain"):
        for (station,model,lead),records in groups(rows,target).items():
            try:
                folds,tr,fit,choose,te=blocks(seasonal(records),lead,boundary)
                baseline="climatology" if target=="rain" else "numerical"
                candidates={baseline:None,**factories(target=="rain")}
                if target!="rain":candidates["bias"]=None
                def predict(name,a,b):
                    if name=="numerical":return np.array([r[1][0 if target=="max" else 1] for r in b])
                    return predictions(name,candidates[name],a,b,target)
                val={name:float(np.mean([loss(b,predict(name,a,b),target) for a,b in folds])) for name in candidates}
                selected=min(val,key=val.get)
                fp=predict(selected,tr,fit);cp=predict(selected,tr,choose);hp=predict(selected,tr,te)
                fy=np.array([r[2] for r in fit]);cy=np.array([r[2] for r in choose]);hy=np.array([r[2] for r in te])
                bp=predict(baseline,tr,te)
                out=dict(station=station,model=model,lead_days=lead,target=target,selected=selected,validation=val,
                    train_days=len(tr),calibration_days=len(fit),calibration_selection_days=len(choose),test_days=len(te),
                    test_start=str(te[0][0]),test_end=str(te[-1][0]),baseline=loss(te,bp,target),uncalibrated=loss(te,hp,target))
                if target=="rain":
                    methods=calibrators(fp,fy)
                    calibration_validation={k:loss(choose,f(cp),target) for k,f in methods.items()}
                    # Choose calibration on development only; compare climatology on the same block.
                    method=min(calibration_validation,key=calibration_validation.get)
                    fallback=loss(choose,predict(baseline,tr,choose),target)<=calibration_validation[method]
                    final=bp if fallback else methods[method](hp)
                    out.update(metric="brier",calibration_method=method,calibration_validation=calibration_validation,
                        fallback_to_baseline=fallback,final=loss(te,final,target))
                else:
                    # Choose residual interval using data before the holdout; no test-derived radius.
                    q=radius(np.abs(fy-fp))
                    out.update(metric="mae",final=out["uncalibrated"],interval_nominal_coverage=.9,
                        interval_empirical_coverage=float(np.mean(np.abs(hy-hp)<=q)),interval_mean_width=2*q)
                out["passes_holdout_baseline"]=out["final"]<out["baseline"]
                results.append(out)
            except ValueError as exc:
                skipped.append(dict(station=station,model=model,lead_days=lead,target=target,reason=str(exc)))
    if not results:raise ValueError("No eligible groups; extend archive into the new holdout")
    return dict(schema_version=4,kind="retrospective_unverified",deployable=False,holdout_start=str(boundary),
        features=["forecast_max","forecast_min","forecast_precipitation","season_sin","season_cos"],results=results,skipped=skipped,
        note="New calendar holdout excludes 2025; retrospective availability remains unverified. No deployable artifacts.")
