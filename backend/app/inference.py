"""Trusted local model inference; never accepts artifact paths from clients."""
import json
import math
import os
from pathlib import Path
from pydantic import BaseModel, Field
from .model_gate import approved
from fastapi import APIRouter, HTTPException

router=APIRouter(prefix="/api/v1/ai",tags=["AI"])

class Input(BaseModel):
    station: str=Field(min_length=1,max_length=32)
    source: str="Open-Meteo"
    model: str="provider_default"
    forecast_max: float=Field(ge=-90,le=60)
    forecast_min: float=Field(ge=-90,le=60)
    forecast_precipitation: float=Field(ge=0,le=3000)
    rain_probability: float=Field(ge=0,le=1)
    lead_days: int=Field(ge=1,le=7)

@router.get("/status")
def status():
    folder=os.getenv("METEOAI_MODEL_DIR")
    return {"configured":bool(folder),"approved":bool(folder and approved(folder)),"kind":"experimental_local_artifacts"}

@router.post("/correct")
def correct(item: Input):
    if item.forecast_min>item.forecast_max:
        raise HTTPException(422,"Inverted temperatures")
    base={"max":item.forecast_max,"min":item.forecast_min,"rain":item.rain_probability}
    result=dict(base)
    used={}
    folder=os.getenv("METEOAI_MODEL_DIR")
    if folder and approved(folder):
        try:
            import joblib
        except ImportError:
            return {"baseline":base,"corrected":result,"models_used":used,"kind":"baseline"}
        path=Path(folder)
        x=[[item.forecast_max,item.forecast_min,item.forecast_precipitation,item.rain_probability,item.lead_days]]
        for target in base:
            try:
                report=json.loads((path/f"{target}.json").read_text(encoding="utf-8"))
                if report["selected"]=="baseline" or (report["station"],report["source"],report["model"])!=(item.station,item.source,item.model):
                    continue
                artifact=joblib.load(path/f"{target}.joblib")
                if target=="rain":
                    model,calibration=artifact
                    value=float(calibration.predict(model.predict_proba(x)[:,1])[0])
                    if not 0<=value<=1:
                        continue
                else:
                    value=base[target]+float(artifact.predict(x)[0])
                    if not -90<=value<=60:
                        continue
                if math.isfinite(value):
                    result[target]=value
                    used[target]=report["selected"]
            except Exception:
                continue
    if result["min"]>result["max"]:
        for target in ("min","max"):
            result[target]=base[target]
            used.pop(target,None)
    return {"baseline":base,"corrected":result,"models_used":used,"kind":"ai_corrected" if used else "baseline"}
