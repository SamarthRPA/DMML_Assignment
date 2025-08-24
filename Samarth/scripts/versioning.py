import os
import json
from datetime import datetime
import pandas as pd
from io import StringIO

# --- 1. Define the Raw Data ---
# This represents the initial state of your dataset.
raw_data_v1 = "clean_20250823_174307.csv"

# --- 2. Versioning Function ---
def create_version(data_df, version_tag, message, base_dir="data"):
    """
    Saves a snapshot of a DataFrame and its metadata.

    Args:
        data_df (pd.DataFrame): The DataFrame to version.
        version_tag (str): A unique tag for this version (e.g., 'v1.0').
        message (str): A description of the changes in this version.
        base_dir (str): The root directory for data storage.
    """
    # Create a timestamp for the version
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    version_dir = os.path.join(base_dir, "versions", f"{ts}_{version_tag}")
    os.makedirs(version_dir, exist_ok=True)

    # Define file paths
    data_path = os.path.join(version_dir, "data.csv")
    metadata_path = os.path.join(version_dir, "metadata.json")

    # Save the data
    data_df.to_csv(data_path, index=False)

    # Create and save metadata
    metadata = {
        "version_tag": version_tag,
        "timestamp": ts,
        "source": "Generated from script",
        "change_log": message,
        "file_path": data_path,
        "num_records": len(data_df)
    }
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=4)

    print(f"Successfully created version '{version_tag}' in '{version_dir}'")
    return version_dir

# --- 3. Main Execution Logic ---
if __name__ == "__main__":
    # Ensure the base data directory exists
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/versions", exist_ok=True)

    # --- Create Version 1.0 ---
    df_v1 = pd.read_csv(StringIO(raw_data_v1))
    # Save the raw file for reference
    df_v1.to_csv("data/raw/initial_data.csv", index=False)
    create_version(
        data_df=df_v1,
        version_tag="v1.0",
        message="Initial commit of the raw customer churn dataset."
    )

    # --- Create Version 1.1 (Simulating a change) ---
    # For example, let's add a new customer and correct a record
    df_v2 = df_v1.copy()
    # Correcting a typo (e.g., gender_Male was FALSE, should be TRUE)
    df_v2.loc[df_v2['customer_id'] == '7590-VHVEG', 'gender_Male'] = 'TRUE'
    # Adding a new customer
    new_customer = pd.DataFrame([{
        'customer_id': '1234-ABCDE',
        'years_as_customer': 5,
        'churn': 0,
        'gender_Male': 'TRUE'
    }])
    df_v2 = pd.concat([df_v2, new_customer], ignore_index=True)

    create_version(
        data_df=df_v2,
        version_tag="v1.1",
        message="Corrected gender for customer 7590-VHVEG. Added one new customer record."
    )

