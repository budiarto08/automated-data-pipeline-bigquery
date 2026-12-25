import pandas as pd
from pathlib import Path

input_path = Path("data/raw/data_ops.csv")
output_path = Path("data/clean/data_ops_clean.csv")

df = pd.read_csv(input_path)

df.columns = df.columns.str.strip().str.lower()
df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.date
df["delay_menit"] = pd.to_numeric(df["delay_menit"], errors="coerce").fillna(0).astype(int)
df = df.drop_duplicates()
df["status"] = df["delay_menit"].apply(lambda x: "On Time" if x == 0 else "Delay")

output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(f"Clean data saved: {output_path} ({len(df)} rows)")
