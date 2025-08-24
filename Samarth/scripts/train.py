import os, sqlite3, json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
from utils import FEATURE_DB, MODELS_DIR, TARGET_COL

con = sqlite3.connect(FEATURE_DB)
df = pd.read_sql("SELECT * FROM features", con)
con.close()

if TARGET_COL not in df.columns:
    raise SystemExit(f"Target column '{TARGET_COL}' not found in features. Available: {df.columns.tolist()}")

# X / y split
y_raw = df[TARGET_COL]
# Normalize labels to {0,1}
y = y_raw.astype(str).str.strip().str.lower().map({"1":1,"0":0,"true":1,"false":0,"yes":1,"no":0})
if y.isna().any():
    # Coerce numeric leftovers
    y = y.fillna(pd.to_numeric(y_raw, errors="coerce")).fillna(0).astype(int)

X = df.drop(columns=[TARGET_COL])

# Keep only numeric features for this simple baseline
X = X.select_dtypes(include=["number"]).copy()

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

models = {
    "logreg": LogisticRegression(max_iter=1000),
    "rf": RandomForestClassifier(n_estimators=200, random_state=42)
}

os.makedirs(MODELS_DIR, exist_ok=True)
metrics = {}

for name, model in models.items():
    model.fit(X_train_s if name=="logreg" else X_train, y_train)
    preds = model.predict(X_test_s if name=="logreg" else X_test)

    acc = accuracy_score(y_test, preds)
    # Compute metrics with labels present
    labels_present = sorted(pd.unique(y_test))
    pos_label = 1 if 1 in labels_present else labels_present[-1]
    prec = precision_score(y_test, preds, pos_label=pos_label, zero_division=0)
    rec  = recall_score(y_test, preds, pos_label=pos_label, zero_division=0)
    f1   = f1_score(y_test, preds, pos_label=pos_label, zero_division=0)

    metrics[name] = {"accuracy": acc, "precision": prec, "recall": rec, "f1": f1}

    joblib.dump(model, os.path.join(MODELS_DIR, f"{name}.pkl"))
    if name=="logreg":
        joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.pkl"))

with open(os.path.join(MODELS_DIR, "metrics.json"), "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print("Training complete. Metrics:")
print(json.dumps(metrics, indent=2))
