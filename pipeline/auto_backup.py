"""Daily verified SQLite snapshots with bounded retention on the data volume."""
import os
from datetime import datetime,timezone
from pathlib import Path
from .backup import backup

def daily_backup(db,folder,keep=7,now=None):
    if not 1<=keep<=90:raise ValueError("Invalid retention")
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    day=(now or datetime.now(timezone.utc)).date().isoformat()
    dest=folder/f"weather-{day}.sqlite3"
    if not dest.exists():
        tmp=folder/f".weather-{day}.tmp"
        tmp.unlink(missing_ok=True)
        backup(db,tmp)
        tmp.replace(dest)
    snapshots=sorted(p for p in folder.glob("weather-????-??-??.sqlite3") if p.is_file() and not p.is_symlink())
    for old in snapshots[:-keep]:old.unlink()
    return dest

if __name__=="__main__":
    print("Backup ready:",daily_backup("data/weather.sqlite3","data/backups",int(os.getenv("BACKUP_KEEP_DAYS","7"))).name)
