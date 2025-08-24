import os
import glob
import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer
from utils import PROCESSED_DIR, ts, TARGET_COL

# Column renaming to map many common variants to canonical names
RENAMES = {
    "customerid": "customer_id",
    "customer_id": "customer_id",
    "gender": "gender",
    "age": "age",
    "annual_income": "annual_income",
    "estimatedsalary": "annual_income",
    "total_spend": "total_spend",
    "balance": "total_spend",
    "years_as_customer": "years_as_customer",
    "tenure": "years_as_customer",
    "num_of_purchases": "num_of_purchases",
    "numofproducts": "num_of_purchases",
    "average_transaction_amount": "average_transaction_amount",
    "num_of_returns": "num_of_returns",
    "num_of_support_contacts": "num_of_support_contacts",
    "satisfaction_score": "satisfaction_score",
    "last_purchase_days_ago": "last_purchase_days_ago",
    "email_opt_in": "email_opt_in",
    "promotion_response": "promotion_response",
    "exited": "churn",
    "churn": "churn"
}

NUMERIC = [
    "age", "annual_income", "total_spend", "years_as_customer", "num_of_purchases",
    "average_transaction_amount", "num_of_returns", "num_of_support_contacts", "last_purchase_days_ago"
]
CATEG = ["gender", "satisfaction_score", "promotion_response", "email_opt_in"]

# Find latest raw snapshot
snapshots = sorted(glob.glob(os.path.join(PROCESSED_DIR, "raw_snapshot_*")))
if not snapshots:
    raise SystemExit("No raw_snapshot_* found — run ingest first.")
latest = snapshots[-1]

# Read all CSV files
files = sorted(glob.glob(os.path.join(latest, "*.csv")))
if not files:
    raise SystemExit(f"No CSVs in {latest}")

dfs = []
for fp in files:
    df = pd.read_csv(fp)
    if df.empty:
        print(f"Warning: {fp} is empty. Skipping.")
        continue

    # Normalize headers & rename
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.rename(columns=RENAMES)

    # Keep only relevant columns
    keep = set(NUMERIC + CATEG + [TARGET_COL, "customer_id"])
    df = df[[c for c in df.columns if c in keep]].copy()

    # Coerce target to binary 0/1
    if TARGET_COL in df.columns:
        if df[TARGET_COL].dtype == bool:
            df[TARGET_COL] = df[TARGET_COL].astype(int)
        else:
            df[TARGET_COL] = df[TARGET_COL].astype(str).str.strip().str.lower().map({
                "1": 1, "0": 0, "true": 1, "false": 0, "yes": 1, "no": 0
            }).fillna(pd.to_numeric(df[TARGET_COL], errors="coerce")).fillna(0).astype(int)

    # Convert numeric columns
    for c in NUMERIC:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    # Convert categorical columns
    for c in CATEG:
        if c in df.columns:
            df[c] = df[c].astype("string")

    dfs.append(df)

# Combine all files
data = pd.concat(dfs, ignore_index=True)

# Simple imputations
num_imp = SimpleImputer(strategy="median")
for c in NUMERIC:
    if c in data.columns:
        data[c] = num_imp.fit_transform(data[[c]]).ravel()  # flatten to 1D

cat_imp = SimpleImputer(strategy="most_frequent")
for c in CATEG:
    if c in data.columns:
        data[c] = cat_imp.fit_transform(data[[c]]).ravel()  # flatten to 1D

# One-hot encode gender (drop_first to avoid dummy trap)
if "gender" in data.columns:
    dummies = pd.get_dummies(data["gender"], prefix="gender", drop_first=True)
    data = pd.concat([data.drop(columns=["gender"]), dummies], axis=1)

# Save cleaned dataset
out_path = os.path.join(PROCESSED_DIR, f"clean_{ts()}.csv")
data.to_csv(out_path, index=False)

print(f"Prepared data saved → {out_path} (rows={len(data)})")
