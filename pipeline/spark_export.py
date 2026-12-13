"""Export validated local observations to partitioned Parquet with Spark."""
import argparse
from contextlib import closing
from pathlib import Path
import tempfile
import csv
from .store import connect

def main():
    from pyspark.sql import SparkSession
    from pyspark.sql.types import StructType,StructField,StringType,DoubleType,IntegerType
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="data/weather.sqlite3")
    p.add_argument("--out",default="data/parquet/observations")
    a=p.parse_args()
    schema=StructType([StructField(n,t,True) for n,t in [
        ("station",StringType()),("day",StringType()),("temp_min",DoubleType()),("temp_max",DoubleType()),
        ("temp_mean",DoubleType()),("precipitation",DoubleType()),("humidity",DoubleType()),
        ("precipitation_trace",IntegerType()),("source",StringType()),("retrieved_at",StringType())]])
    spark=SparkSession.builder.master("local[2]").appName("MeteoAI").getOrCreate()
    try:
        with closing(connect(a.db)) as conn:
            rows=conn.execute("SELECT station,day,temp_min,temp_max,temp_mean,precipitation,humidity,precipitation_trace,source,retrieved_at FROM observations").fetchall()
        if not rows:
            raise ValueError("No observations to export")
        spark.createDataFrame(rows,schema).write.mode("overwrite").partitionBy("station").parquet(a.out)
    finally:
        spark.stop()
if __name__=="__main__":
    main()
