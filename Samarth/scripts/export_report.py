import os, glob, json, sqlite3, pandas as pd
from utils import REPORTS_DIR, MODELS_DIR, FEATURE_DB

os.makedirs(REPORTS_DIR, exist_ok=True)
report_md = os.path.join(REPORTS_DIR, "model_report.md")

# Load metrics
metrics_path = os.path.join(MODELS_DIR, "metrics.json")
metrics = {}
if os.path.exists(metrics_path):
    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

# Load feature columns
con = sqlite3.connect(FEATURE_DB)
df = pd.read_sql("SELECT * FROM features LIMIT 5", con)
con.close()

with open(report_md, "w", encoding="utf-8") as f:
    f.write("# Model Training Report\n\n")
    f.write("## Metrics\n\n")
    if metrics:
        for m, vals in metrics.items():
            f.write(f"### {m}\n\n")
            for k, v in vals.items():
                f.write(f"- {k}: {v:.4f}\n")
            f.write("\n")
    else:
        f.write("No metrics found. Run training first.\n\n")

    f.write("## Feature Sample (top 5 rows)\n\n")
    f.write(df.to_markdown(index=False))
    f.write("\n")

print(f"Wrote report → {report_md}")
