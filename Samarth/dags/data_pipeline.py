# dags/churn_pipeline_dag.py
from datetime import datetime, timedelta
import os
from airflow import DAG
from airflow.operators.bash import BashOperator

# DAG defaults
default_args = {
    "owner": "airflow",
    "retries": 0,                  # no retries as requested
    "retry_delay": timedelta(minutes=1),
}

# Environment (all come from container env/.env via docker-compose)
PROJECT_HOME = os.environ.get("PROJECT_HOME", "/opt/airflow")
SCRIPTS_DIR = os.path.join(PROJECT_HOME, "scripts")

with DAG(
    dag_id="churn_pipeline",
    default_args=default_args,
    description="End-to-end churn pipeline (ingest → S3 → validate → prepare → transform/store → feature store → version → model)",
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,        # trigger manually; change to '@daily' if needed
    catchup=False,
    max_active_runs=1,
) as dag:

    t1_ingest = BashOperator(
        task_id="ingest",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/ingest.py",
    )

    t2_raw_storage = BashOperator(
        task_id="validate",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/validate.py",
    )

    t3_validate = BashOperator(
        task_id="prepare",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/prepare.py",
    )

    t4_prepare = BashOperator(
        task_id="transform",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/transform.py",
    )

    t5_train = BashOperator(
        task_id="train",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/train.py",
    )

    t6_export_report = BashOperator(
        task_id="export_report",
        bash_command=f"cd {PROJECT_HOME} && python {SCRIPTS_DIR}/export_report.py",
    )

    t1_ingest >> t2_raw_storage >> t3_validate >> t4_prepare >> t5_train \
        >> t6_export_report 