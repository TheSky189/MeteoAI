"""Create a consistent SQLite backup without stopping the collector."""
import argparse,sqlite3
from pathlib import Path
from contextlib import closing

def backup(source,destination):
    source=Path(source).resolve()
    destination=Path(destination).resolve()
    if not source.is_file() or source==destination or destination.exists():raise ValueError("Invalid source or destination")
    destination.parent.mkdir(parents=True,exist_ok=True)
    try:
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as a, closing(sqlite3.connect(destination)) as b:
            a.backup(b)
            if b.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("Backup integrity failed")
    except Exception:
        destination.unlink(missing_ok=True)
        raise

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="data/weather.sqlite3")
    p.add_argument("--out",required=True)
    a=p.parse_args()
    backup(a.db,a.out)
