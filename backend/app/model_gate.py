"""Fail closed unless a trusted local manifest and explicit approval are present."""
import hashlib,json
from pathlib import Path
import os

def approved(folder):
    try:
        path=Path(folder)
        m=json.loads((path/"manifest.json").read_text(encoding="utf-8"))
        if m["schema_version"]!=1 or m["kind"]!="prospective_training_candidate" or m["production_approved"] is not True:
            return False
        if os.getenv("METEOAI_APPROVED_VERSION")!=m["version"] or not m["version"]:
            return False
        files=m["files"]
        required={f"{t}.json" for t in ("max","min","rain")}
        if not required<=set(files):return False
        for name,digest in files.items():
            if name not in {f"{t}.{ext}" for t in ("max","min","rain") for ext in ("json","joblib")}:return False
            p=path/name
            if not p.is_file() or p.is_symlink():return False
            with p.open("rb") as f:
                if hashlib.file_digest(f,"sha256").hexdigest()!=digest:return False
        for t in ("max","min","rain"):
            r=json.loads((path/f"{t}.json").read_text(encoding="utf-8"))
            if r["selected"]!="baseline" and f"{t}.joblib" not in files:return False
        return True
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return False
