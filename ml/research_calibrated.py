"""Chronological research protocol v3; no production artifacts."""
from datetime import timedelta
import math
import numpy as np
from .research_compare import groups,factories,predictions,loss

def partitions(rows,lead):
    if len(rows)<180:raise ValueError("At least 180 complete days required")
    n=len(rows)
    for a,b in ((.45,.55),(.55,.65),(.65,.8),(.8,1)):
        start,end=int(n*a),int(n*b)
        test=rows[start:end]
        cutoff=test[0][0]-timedelta(days=lead+7)
        train=[r for r in rows[:start] if r[0]<cutoff]
        if len(train)<45 or len(test)<15:raise ValueError("Insufficient independent days")
        yield train,test

def radius(errors,coverage=.9):
    values=sorted(float(v) for v in errors)
    if not values or not 0<coverage<1:raise ValueError("Invalid calibration")
    rank=math.ceil((len(values)+1)*coverage)
    if rank>len(values):raise ValueError("Insufficient calibration scores")
    return values[rank-1]

def evaluate(rows):
    from sklearn.isotonic import IsotonicRegression
    rows=list(rows);results=[];skipped=[]
    for target in ("max","min","rain"):
        for (station,model,lead),records in groups(rows,target).items():
            try:
                splits=list(partitions(records,lead))
                simple="climatology" if target=="rain" else "bias"
                candidates={simple:None,**factories(target=="rain")}
                # Numerical temperature forecast can win on validation.
                def predict(name,tr,te):
                    if name=="numerical":return np.array([r[1][0 if target=="max" else 1] for r in te])
                    return predictions(name,candidates[name],tr,te,target)
                names=list(candidates)+([] if target=="rain" else ["numerical"])
                validation={name:float(np.mean([loss(te,predict(name,tr,te),target) for tr,te in splits[:2]])) for name in names}
                chosen=min(validation,key=validation.get)
                # Freeze estimator training before calibration. Never refit on holdout.
                tr,cal=splits[2]
                holdout_start=splits[3][1][0][0]
                cal=[r for r in cal if r[0]<holdout_start-timedelta(days=lead+7)]
                te=splits[3][1]
                if len(cal)<15:raise ValueError("Insufficient embargoed calibration days")
                cp=predict(chosen,tr,cal);hp=predict(chosen,tr,te)
                cy=np.array([r[2] for r in cal]);hy=np.array([r[2] for r in te])
                # Baseline uses identical frozen training window.
                baseline="climatology" if target=="rain" else "numerical"
                bp=predict(baseline,tr,te)
                result=dict(station=station,model=model,lead_days=lead,target=target,selected=chosen,validation=validation,
                    train_days=len(tr),calibration_days=len(cal),test_days=len(te),test_start=str(te[0][0]),test_end=str(te[-1][0]),
                    baseline=loss(te,bp,target),uncalibrated=loss(te,hp,target))
                if target=="rain":
                    if len(set(cy))<2:raise ValueError("Missing calibration class")
                    calibrated=IsotonicRegression(out_of_bounds="clip").fit(cp,cy).predict(hp)
                    result.update(metric="brier",calibrated=loss(te,calibrated,target))
                else:
                    q=radius(np.abs(cy-cp))
                    result.update(metric="mae",interval_nominal_coverage=.9,interval_half_width=q,
                        interval_empirical_coverage=float(np.mean(np.abs(hy-hp)<=q)),interval_mean_width=2*q)
                # Holdout gate is an acceptance assessment, not a second model-selection loop.
                measured=result.get("calibrated",result["uncalibrated"])
                result["passes_holdout_baseline"]=bool(measured<result["baseline"])
                results.append(result)
            except ValueError as exc:
                skipped.append(dict(station=station,model=model,lead_days=lead,target=target,reason=str(exc)))
    if not results:raise ValueError("No eligible calibration groups")
    return dict(schema_version=3,kind="retrospective_unverified",deployable=False,results=results,skipped=skipped,
        rain_threshold_mm=.1,interval_note="Empirical split residual intervals; nominal coverage is not guaranteed for dependent weather data.",
        rain_note="Isotonic calibration on a separate chronological block; no provider probability comparator in historical archive.")
