"""Local artifact manifest. Research reports cannot authorize production inference."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def write_manifest(folder,dataset,version):
    folder=Path(folder)
    if not version or "/" in version or "\\" in version:raise ValueError("Invalid version")
    files={p.name:sha(p) for p in sorted(folder.iterdir()) if p.is_file() and p.suffix in (".json",".joblib") and p.name!="manifest.json"}
    report={"schema_version":1,"version":version,"created_at":datetime.now(timezone.utc).isoformat(),
        "kind":"prospective_training_candidate","production_approved":False,"dataset_sha256":sha(dataset),"files":files}
    (folder/"manifest.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report
