# jobsrc/mini_etl.py
import os
import shutil
import ray
import pandas as pd
import ray.data as rd

# Connect to the running cluster started with `ray start ...`
ray.init(address="auto")

# --- Input (toy) ---
df = pd.DataFrame({
    "user": [1, 1, 2, 3],
    "event": ["click", "buy", "buy", "click"],
    "val": [3, 50, 40, 2],
})

ds = rd.from_pandas(df)

# --- Transform ---
def mark(batch: pd.DataFrame) -> pd.DataFrame:
    batch["is_buy"] = (batch["event"] == "buy").astype(int)
    return batch

enriched = ds.map_batches(mark, batch_format="pandas")

# --- Aggregate ---
agg = enriched.groupby("user").sum(["val", "is_buy"])
result = agg.take_all()
print("Aggregated:", result)

# --- Output paths ---
OUT_DIR = os.environ.get("OUT_DIR", os.getcwd())
PARQUET_DIR = os.path.join(OUT_DIR, "out_parquet")
CSV_DIR = os.path.join(OUT_DIR, "out_csv")

for p in (PARQUET_DIR, CSV_DIR):
    if os.path.exists(p):
        shutil.rmtree(p)

agg.write_parquet(PARQUET_DIR)
agg.write_csv(CSV_DIR)

print(f"Wrote Parquet to: {PARQUET_DIR}")
print(f"Wrote CSV to:     {CSV_DIR}")

ray.shutdown()