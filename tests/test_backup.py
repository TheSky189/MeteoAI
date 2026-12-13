import sqlite3
import pytest
from pipeline.backup import backup

def test_backup(tmp_path):
    src=tmp_path/"source.db";dst=tmp_path/"backup.db"
    with sqlite3.connect(src) as c:
        c.execute("create table a(value integer)")
        c.execute("insert into a values (42)")
    backup(src,dst)
    with sqlite3.connect(dst) as c:assert c.execute("select value from a").fetchone()==(42,)
    with pytest.raises(ValueError):backup(src,dst)
