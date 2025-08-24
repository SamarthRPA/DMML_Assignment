#Import 2 Data Soruces - CSV and SQL Lite
import os
import shutil
import glob
import sqlite3
import pandas as pd
from utils import RAW_DIR, PROCESSED_DIR, ts, ensure_dirs
 
# Ensure necessary directories exist
ensure_dirs()
 
# Create a dated snapshot folder inside processed
dest_dir = os.path.join(PROCESSED_DIR, f"raw_snapshot_{ts()}")
os.makedirs(dest_dir, exist_ok=True)
 
# --- CSV INGESTION ---
csvs = [f for f in glob.glob(os.path.join(RAW_DIR, "*")) if f.lower().endswith(".csv")]
 
print("RAW_DIR =", RAW_DIR)
print("Absolute RAW_DIR:", os.path.abspath(RAW_DIR))
print("Found CSVs:", csvs)
 
csv_dfs = []
if not csvs:
    print(f"No CSVs found in {RAW_DIR}. Place raw files there and re-run.")
else:
    for f in csvs:
        print(f"Ingesting: {os.path.basename(f)}")
        shutil.copy2(f, dest_dir)
        csv_dfs.append(pd.read_csv(f))
    print(f"Copied {len(csvs)} file(s) to {dest_dir}")
 
# --- SQLITE INGESTION ---
sqlite_path = os.path.join(RAW_DIR, "telco.db")   # keep DB inside RAW_DIR
sqlite_df = pd.DataFrame()
if os.path.exists(sqlite_path):
    conn = sqlite3.connect(sqlite_path)
    sqlite_df = pd.read_sql("SELECT * FROM telco_customers", conn)
    conn.close()
    print(f"Ingested {len(sqlite_df)} rows from SQLite database")
else:
    print("No SQLite DB found in RAW_DIR. Run ingest_sqlite.py first to create it.")
 
# --- MERGING DATA ---
final_df = pd.concat(csv_dfs + [sqlite_df], ignore_index=True).drop_duplicates()
 
print(f"Final merged dataset shape: {final_df.shape}")
 
# Save merged dataset into snapshot
final_csv_path = os.path.join(dest_dir, "merged_telco_data.csv")
final_df.to_csv(final_csv_path, index=False)
print(f"Merged dataset saved to {final_csv_path}")