import json
import os

import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account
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

# Upload to BigQuery
sa_info = json.loads(os.environ["GCP_SA_KEY"])
credentials = service_account.Credentials.from_service_account_info(sa_info)
client = bigquery.Client(credentials=credentials, project=sa_info["project_id"])

dataset_id = f'{sa_info["project_id"]}.ops_data'
dataset = bigquery.Dataset(dataset_id)
dataset.location = "asia-southeast2"
client.create_dataset(dataset, exists_ok=True)

table_id = f"{dataset_id}.data_ops_clean"
job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
job.result()
print(f"Uploaded {len(df)} rows to {table_id}")
