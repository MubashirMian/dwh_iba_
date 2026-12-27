"""
dags/dag_mart_cold_chain.py
Orchestration DAG for Phase 3: End-to-End Traceability & Cold Chain Performance Data Mart.
High-frequency micro-batch schedule (every 5 minutes) streaming IoT telemetry from
07_iot_streaming_data.csv, validating dynamic temperature/humidity limits in dbt Silver,
aggregating hourly thermal exposure & carrier OTIF in dbt Gold, and emitting metrics.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "pharma_data_platform",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

PG_ENV = {
    "PATH": "/home/airflow/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "DBT_LOG_PATH": "/tmp/dbt_logs",
    "DBT_TARGET_PATH": "/tmp/dbt_target",
    "POSTGRES_HOST": "postgres",
    "POSTGRES_PORT": "5432",
    "POSTGRES_DB": "dwh",
    "POSTGRES_USER": "pharma_admin",
    "POSTGRES_PASSWORD": "pharma_secret_pw",
    "PUSHGATEWAY_URL": "pushgateway:9091",
}

with DAG(
    dag_id="dag_mart_cold_chain",
    default_args=default_args,
    description="High-frequency micro-batch telemetry & OTIF ELT for Phase 3 Cold Chain Mart",
    schedule_interval="*/5 * * * *",
    start_date=datetime(2023, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["pharma", "cold_chain", "iot", "telemetry", "phase3", "dbt"],
) as dag:

    # 1. Idempotent Bronze Load (re-loads only changed SHA-256 files)
    task_cc_bronze_ingest = BashOperator(
        task_id="task_cc_bronze_ingest",
        bash_command="python /opt/airflow/scripts/load_bronze.py",
        env=PG_ENV,
    )

    # 2. Stream Live IoT Micro-Batch into Bronze
    task_cc_stream_live_batch = BashOperator(
        task_id="task_cc_stream_live_batch",
        bash_command="python /opt/airflow/scripts/stream_live_iot_batch.py",
        env=PG_ENV,
    )

    # 2. Transform Cold-Chain Silver Telemetry (dynamic range & excursion validation)
    task_cc_dbt_silver = BashOperator(
        task_id="task_cc_dbt_silver",
        bash_command=(
            "cd /opt/airflow/dbt && dbt run --profiles-dir . "
            "--select silver_iot_telemetry silver_manufacturer_deliveries"
        ),
        env=PG_ENV,
    )

    # 3. Build Cold-Chain Gold Dimensions & Hourly Thermal / OTIF Facts
    task_cc_dbt_gold = BashOperator(
        task_id="task_cc_dbt_gold",
        bash_command=(
            "cd /opt/airflow/dbt && dbt run --profiles-dir . "
            "--select dim_device dim_vehicle fact_iot_telemetry_hourly fact_shipment_line"
        ),
        env=PG_ENV,
    )

    # 4. Run dbt Integrity Tests on Cold-Chain Models
    task_cc_dbt_test = BashOperator(
        task_id="task_cc_dbt_test",
        bash_command=(
            "cd /opt/airflow/dbt && dbt test --profiles-dir . "
            "--select dim_device dim_vehicle fact_iot_telemetry_hourly fact_shipment_line"
        ),
        env=PG_ENV,
    )

    # 5. Push Phase 3 Telemetry & OTIF Metrics to Prometheus Pushgateway
    task_cc_push_metrics = BashOperator(
        task_id="task_cc_push_metrics",
        bash_command="python /opt/airflow/scripts/refresh_cold_chain_telemetry.py",
        env=PG_ENV,
    )

    task_cc_bronze_ingest >> task_cc_stream_live_batch >> task_cc_dbt_silver >> task_cc_dbt_gold >> task_cc_dbt_test >> task_cc_push_metrics
