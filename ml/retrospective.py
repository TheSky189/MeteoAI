"""Offline research only: fixed-lead archives are not prospective evidence."""
import argparse,csv,json
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict

def evaluate(rows):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_absolute_error
    groups=defaultdict(list)
    for r in rows:
        try:
            if r["availability"]!="retrospective_unverified": continue
            d=date.fromisoformat(r["valid_day"])
            x=[float(r[k]) for k in ("forecast_max","forecast_min","forecast_precipitation","lead_days")]
            y=float(r["observed_max"])
            import math
            if not all(math.isfinite(v) for v in x+[y]): continue
            groups[r["station"],r["model"],int(x[-1])].append((d,x,y))
        except (ValueError,TypeError,KeyError): continue
    results=[]
    for (station,model,lead),values in groups.items():
        by_day={v[0]:v for v in values}
        days=sorted(by_day)
        if len(days)<90: continue
        cutoff=days[int(len(days)*.8)]
        train=[by_day[d] for d in days if d<cutoff-timedelta(days=lead+7)]
        test=[by_day[d] for d in days if d>=cutoff]
        if len(train)<60: continue
        estimator=RandomForestRegressor(n_estimators=100,min_samples_leaf=5,random_state=42,n_jobs=2)
        estimator.fit([v[1] for v in train],[v[2]-v[1][0] for v in train])
        base=[v[1][0] for v in test]; actual=[v[2] for v in test]
        corrected=[p+float(e) for p,e in zip(base,estimator.predict([v[1] for v in test]))]
        results.append(dict(station=station,model=model,lead_days=lead,train_days=len(train),test_days=len(test),cutoff=str(cutoff),baseline_mae=mean_absolute_error(actual,base),corrected_mae=mean_absolute_error(actual,corrected)))
    if not results: raise ValueError("Insufficient complete historical records")
    return {"kind":"retrospective_unverified","deployable":False,"results":results}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--dataset",required=True)
    p.add_argument("--out",default="data/retrospective.json")
    a=p.parse_args()
    with open(a.dataset,encoding="utf-8") as f: report=evaluate(csv.DictReader(f))
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
