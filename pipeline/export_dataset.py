"""Export prospective training examples from collected real observations."""
import argparse
from contextlib import closing
from pathlib import Path
from .store import connect
from ml.dataset import export

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="data/weather.sqlite3")
    p.add_argument("--out",default="data/training.csv")
    args=p.parse_args()
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    with closing(connect(args.db)) as conn:
        print(f"Exported {export(conn,args.out)} matching records")
if __name__=="__main__":
    main()
