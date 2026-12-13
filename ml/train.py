import argparse
import csv
import json
from pathlib import Path
from datetime import datetime,timezone
from .training import train

def main():
    import joblib
    p=argparse.ArgumentParser()
    p.add_argument("--dataset",required=True)
    p.add_argument("--station",required=True)
    p.add_argument("--source",default="Open-Meteo")
    p.add_argument("--model",default="provider_default")
    p.add_argument("--out",default="data/models")
    a=p.parse_args()
    with open(a.dataset,encoding="utf-8",newline="") as f:
        rows=[r for r in csv.DictReader(f) if (r["station"],r["source"],r["model"])==(a.station,a.source,a.model)]
    version=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    final=Path(a.out)/version
    output=Path(a.out)/("."+version+".tmp")
    output.mkdir(parents=True,exist_ok=False)
    from .rain import train_rain
    for target in ("max","min","rain"):
        report,model=train_rain(rows) if target == 'rain' else train(rows,target)
        if model is not None:
            joblib.dump(model,output/f"{target}.joblib")
        (output/f"{target}.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print(json.dumps(report,indent=2))
    from .registry import write_manifest
    write_manifest(output,a.dataset,version)
    output.rename(final)
if __name__=="__main__":
    main()
