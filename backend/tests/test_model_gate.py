import json,hashlib
from app.model_gate import approved

def test_gate(tmp_path,monkeypatch):
    entries={}
    for t in ("max","min","rain"):
        p=tmp_path/f"{t}.json"
        p.write_text(json.dumps({"selected":"baseline"}))
        entries[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    manifest={"schema_version":1,"version":"test","kind":"prospective_training_candidate","production_approved":False,"files":entries}
    path=tmp_path/"manifest.json"
    path.write_text(json.dumps(manifest))
    monkeypatch.setenv("METEOAI_APPROVED_VERSION","test")
    assert not approved(tmp_path)
    manifest["production_approved"]=True
    path.write_text(json.dumps(manifest))
    assert approved(tmp_path)
    (tmp_path/"max.json").write_text("{}")
    assert not approved(tmp_path)
