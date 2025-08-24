import os, glob, pandas as pd
from utils import PROCESSED_DIR, REPORTS_DIR, ts

REQUIRED_COLS = [
    "customer_id","age","gender","annual_income","total_spend","years_as_customer",
    "num_of_purchases","average_transaction_amount","num_of_returns",
    "num_of_support_contacts","satisfaction_score","last_purchase_days_ago",
    "email_opt_in","promotion_response","churn"
]

snapshots = sorted(glob.glob(os.path.join(PROCESSED_DIR, "raw_snapshot_*")))
if not snapshots:
    raise SystemExit("No raw_snapshot_* found — run ingest step first.")
latest = snapshots[-1]
files = sorted(glob.glob(os.path.join(latest, "*.csv")))
if not files:
    raise SystemExit(f"No CSVs in {latest}")

rows = []
for fp in files:
    df = pd.read_csv(fp)
    # Normalize headers to snake_case for validation
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    nrows = len(df)
    nnull = df.isnull().sum().sum()
    dupes = int(df.duplicated().sum())
    rows.append({
        "file": os.path.basename(fp),
        "rows": nrows,
        "total_null_cells": int(nnull),
        "duplicates": dupes,
        "missing_required_columns": ";".join(missing) if missing else ""
    })

rep = pd.DataFrame(rows)
out_csv = os.path.join(REPORTS_DIR, f"validation_report_{ts()}.csv")
rep.to_csv(out_csv, index=False)
print("Validation summary:")
print(rep.to_string(index=False))
print(f"Saved report → {out_csv}")
