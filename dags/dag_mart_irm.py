"""
dags/dag_mart_irm.py
Orchestration DAG for Phase 2: Inventory, Expiry & Replenishment Data Mart (IRM).
Automates daily snapshot extraction & dbt transformations across:
  01_master_data, 02_manufacturing_data, 03_manufacturer_delivery_data, 04_warehouse_data.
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
    "retry_delay": timedelta(minutes=2),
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
    dag_id="dag_mart_irm",
    default_args=default_args,
    description="Daily snapshot extraction & ELT orchestration for Phase 2 IRM Mart",
    schedule_interval="@daily",
    start_date=datetime(2023, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["pharma", "irm", "inventory", "phase2", "dbt"],
) as dag:

    # 1. Idempotent Bronze Load (re-loads only changed SHA-256 files)
    task_irm_bronze_ingest = BashOperator(
        task_id="task_irm_bronze_ingest",
        bash_command="python /opt/airflow/scripts/load_bronze.py",
        env=PG_ENV,
    )

    # 2. Dynamic Source-to-Bronze Reconciliation Check
    task_irm_check_bronze = BashOperator(
        task_id="task_irm_check_bronze",
        bash_command="python /opt/airflow/scripts/check_irm_bronze.py",
        env=PG_ENV,
    )

    # 3. Transform IRM Silver Views
    task_irm_dbt_silver = BashOperator(
        task_id="task_irm_dbt_silver",
        bash_command=(
            "cd /opt/airflow/dbt && dbt run --profiles-dir . "
            "--select silver_master_data silver_manufacturing_batches "
            "silver_manufacturer_deliveries silver_warehouse_inventory"
        ),
        env=PG_ENV,
    )

    # 4. Build IRM Gold Dimensions, Facts & Daily Health Aggregate
    task_irm_dbt_gold = BashOperator(
        task_id="task_irm_dbt_gold",
        bash_command=(
            "cd /opt/airflow/dbt && dbt run --profiles-dir . "
            "--select dim_date dim_medicine dim_warehouse dim_plant dim_carrier "
            "fact_manufacturing_batch fact_shipment_line fact_inventory agg_inventory_daily_health"
        ),
        env=PG_ENV,
    )

    # 5. Refresh PostgreSQL Declaratively Partitioned Snapshot Table (by date_key)
    task_irm_refresh_partitions = BashOperator(
        task_id="task_irm_refresh_partitions",
        bash_command="python /opt/airflow/scripts/refresh_irm_partitions.py",
        env=PG_ENV,
    )

    # 6. Run dbt Integrity Tests on IRM Models
    task_irm_dbt_test = BashOperator(
        task_id="task_irm_dbt_test",
        bash_command=(
            "cd /opt/airflow/dbt && dbt test --profiles-dir . "
            "--select dim_medicine dim_warehouse dim_plant dim_carrier "
            "fact_manufacturing_batch fact_shipment_line fact_inventory agg_inventory_daily_health"
        ),
        env=PG_ENV,
    )

    # 7. Run IRM Benchmarks & Log to obs.query_log
    task_irm_run_benchmarks = BashOperator(
        task_id="task_irm_run_benchmarks",
        bash_command="python /opt/airflow/scripts/run_irm_bench.py",
        env=PG_ENV,
    )

    (
        task_irm_bronze_ingest
        >> task_irm_check_bronze
        >> task_irm_dbt_silver
        >> task_irm_dbt_gold
        >> task_irm_refresh_partitions
        >> task_irm_dbt_test
        >> task_irm_run_benchmarks
    )
