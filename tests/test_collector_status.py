import json,subprocess
from pipeline.scheduler import cycle

def test_cycle_keeps_later_tasks(tmp_path):
    called=[]
    def run(task,**kwargs):
        called.append(task[2])
        if task[2]=="capture":raise subprocess.CalledProcessError(1,task)
    path=tmp_path/"status.json"
    status=cycle([["python","-m","capture"],["python","-m","score"]],path,run)
    assert called==["capture","score"]
    assert status["ok"] is False
    assert status["tasks"][1]["ok"] is True
    assert json.loads(path.read_text())==status
