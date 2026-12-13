import sqlite3
from datetime import datetime,timezone
from pipeline.auto_backup import daily_backup

def test_daily_idempotence_and_retention(tmp_path):
    src=tmp_path/"db.sqlite3";folder=tmp_path/"backups"
    with sqlite3.connect(src) as c:c.execute("create table a(n int)")
    for day in (1,2,3):
        now=datetime(2026,1,day,tzinfo=timezone.utc)
        path=daily_backup(src,folder,2,now)
        assert daily_backup(src,folder,2,now)==path
    assert sorted(p.name for p in folder.iterdir())==["weather-2026-01-02.sqlite3","weather-2026-01-03.sqlite3"]
