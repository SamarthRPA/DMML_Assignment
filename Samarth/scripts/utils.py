import os
from datetime import datetime

def env_path(var_name, default):
    return os.environ.get(var_name, default)

# Updated paths: data folder now at project root
RAW_DIR = env_path("CHURN_RAW_DIR", "./data/raw")
PROCESSED_DIR = env_path("CHURN_PROCESSED_DIR", "./data/processed")
FEATURE_DB = env_path("CHURN_FEATURE_DB", "./data/feature_store/churn_features.db")
MODELS_DIR = env_path("CHURN_MODELS_DIR", "./data/models")
REPORTS_DIR = env_path("CHURN_REPORTS_DIR", "./data/reports")
TARGET_COL = os.environ.get("CHURN_TARGET_COL", "churn")

def ts():
    """Return a UTC timestamp string for filenames and snapshots"""
    return datetime.utcnow().strftime("%Y%m%d_%H%M%S")

def ensure_dirs():
    """Ensure all necessary directories exist"""
    for p in [RAW_DIR, PROCESSED_DIR, MODELS_DIR, REPORTS_DIR, os.path.dirname(FEATURE_DB)]:
        os.makedirs(p, exist_ok=True)
