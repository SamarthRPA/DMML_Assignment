import os, glob, sqlite3, pandas as pd
from utils import PROCESSED_DIR, FEATURE_DB, ts

clean_files = sorted(glob.glob(os.path.join(PROCESSED_DIR, "clean_*.csv")))
if not clean_files:
    raise SystemExit("No clean_*.csv found — run prepare first.")
latest = clean_files[-1]
df = pd.read_csv(latest)

# Example feature engineering: totals, ratios, recency buckets
if "total_spend" in df.columns and "num_of_purchases" in df.columns:
    df["avg_spend_per_purchase"] = (df["total_spend"] / df["num_of_purchases"].clip(lower=1)).fillna(0)

if "last_purchase_days_ago" in df.columns:
    df["recency_bucket"] = pd.cut(df["last_purchase_days_ago"], bins=[-1,7,30,90,365,10_000],
                                  labels=["<=7d","8-30d","31-90d","91-365d",">1y"])
    df = pd.get_dummies(df, columns=["recency_bucket"], drop_first=True)

# Write to SQLite as our "feature store"
os.makedirs(os.path.dirname(FEATURE_DB), exist_ok=True)
con = sqlite3.connect(FEATURE_DB)
df.to_sql("features", con, if_exists="replace", index=False)
con.close()
print(f"Wrote {len(df)} rows to SQLite feature store → {FEATURE_DB} (table: features)")









def transform(clean_csv: Path):
    import sqlite3, pandas as pd
    tdf = pd.read_csv(clean_csv)
    tdf["tenure_bucket"] = pd.cut(tdf["tenure"], bins=[-1,6,12,24,48,72], labels=["0-6","7-12","13-24","25-48","49-72"])
    tdf["avg_monthly_spend"] = tdf["TotalCharges"] / tdf["tenure"].replace(0,1)
    conn = sqlite3.connect(BASE / "data/warehouse/warehouse.sqlite")
    tdf.to_sql("transformed_telco", conn, if_exists="replace", index=False)
    conn.commit(); conn.close()
    out = BASE / "data/transformed/transformed_telco.csv"
    tdf.to_csv(out, index=False)
    return out