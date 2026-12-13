import os
import subprocess
import sys
import pytest
from pipeline.store import connect,save
from pipeline.observations import normalize

@pytest.mark.skipif(os.getenv("TEST_SPARK")!="1",reason="Spark integration opt-in")
def test_parquet_export(tmp_path):
    db=tmp_path/"weather.db"
    conn=connect(db)
    try:
        save(conn,[normalize({"fecha":"2025-01-01","indicativo":"TEST","tmax":"12","tmin":"4","prec":"0"})])
    finally:
        conn.close()
    out=tmp_path/"parquet"
    subprocess.run([sys.executable,"-m","pipeline.spark_export","--db",str(db),"--out",str(out)],check=True,timeout=180)
    from pyspark.sql import SparkSession
    spark=SparkSession.builder.master("local[2]").appName("MeteoAI-Test").getOrCreate()
    try:
        row=spark.read.parquet(str(out)).first()
        assert row.station=="TEST" and row.temp_max==12
    finally:
        spark.stop()
