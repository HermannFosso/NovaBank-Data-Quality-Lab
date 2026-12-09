"""Entry point for the optional, separate workflow."""
import os
import csv
import json
from decimal import Decimal
from pathlib import Path

from pyspark.sql import SparkSession
from spark_compute import evaluate

here = Path(__file__).resolve().parent
os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"
spark = (SparkSession.builder.master("local[2]").appName("NovaBank-DQ06-synthetic")
         .config("spark.driver.host", "127.0.0.1")
         .config("spark.ui.enabled", "false")
         .config("spark.sql.shuffle.partitions", "4").getOrCreate())
try:
    with (here / "fixture.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames[1:]
        rows = [tuple(row[col] for col in columns) for row in reader]
    frame = spark.createDataFrame(rows, ", ".join(f"{col} STRING" for col in columns))
    oracle = json.loads((here / "oracle.json").read_text(encoding="utf-8"))
    actual = evaluate(frame)
    expected = {key: Decimal(str(value)) for key, value in oracle.items()}
    observed = {key: Decimal(str(value)) for key, value in actual.items()}
    if len(expected) != 28 or observed != expected:
        changed = sorted(key for key in expected.keys() | observed.keys()
                         if expected.get(key) != observed.get(key))
        raise SystemExit(f"FAIL Spark oracle: {len(expected)} expected keys; differences={changed}")
    print(f"PASS Spark {spark.version}: 28 oracle measures on {len(rows)} synthetic rows")
finally:
    spark.stop()
