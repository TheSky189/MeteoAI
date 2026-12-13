import sqlite3,json
from app.monitor import stats

def test_missing_database(tmp_path):
    result=stats(tmp_path)
    assert not result["available"] and result["observations"]==[]

def test_actual_counts_and_gap(tmp_path):
    with sqlite3.connect(tmp_path/"weather.sqlite3") as c:
        c.execute("create table observations(station text, day text)")
        c.executemany("insert into observations values (?,?)",[("0200E","2026-01-01"),("0200E","2026-01-03")])
        c.execute("create table forecast_snapshots(station text,valid_day text,retrieved_at text)")
        c.execute("insert into forecast_snapshots values ('0200E','2026-01-04','2026-01-03T00:00:00Z')")
    (tmp_path/"collector-status.json").write_text(json.dumps({"ok":True,"secret":"not-public","tasks":[{"task":"pipeline.capture","ok":True}]}))
    result=stats(tmp_path)
    assert result["available"] and result["observations"][0]["missing_within_span"]==1
    assert result["forecasts"][0]["count"]==1
    assert "secret" not in result["collector"]
