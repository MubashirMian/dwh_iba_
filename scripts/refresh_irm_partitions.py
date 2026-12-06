#!/usr/bin/env python3
"""
scripts/refresh_irm_partitions.py
Populates/refreshes PostgreSQL declaratively partitioned snapshot fact
`gold.fact_inventory_snapshot` from `gold.fact_inventory`, and creates helpful indexes
on IRM Gold tables. Safe & idempotent.
"""
import os
import psycopg

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB   = os.getenv("POSTGRES_DB", "dwh")
POSTGRES_USER = os.getenv("POSTGRES_USER", "pharma_admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pharma_secret_pw")
CONN_STR = f"host={POSTGRES_HOST} port={POSTGRES_PORT} dbname={POSTGRES_DB} user={POSTGRES_USER} password={POSTGRES_PASSWORD}"

def refresh_partitions():
    with psycopg.connect(CONN_STR) as conn:
        with conn.cursor() as cur:
            # 1. Ensure partitioned schema exists
            ddl_path = "/workspace/sql/ddl/04_irm_partitioned_snapshot.sql"
            if not os.path.exists(ddl_path):
                ddl_path = "/opt/airflow/sql/ddl/04_irm_partitioned_snapshot.sql"
            with open(ddl_path, "r", encoding="utf-8") as f:
                cur.execute(f.read())

            # 2. Idempotent atomic refresh of partitioned table
            cur.execute("TRUNCATE TABLE gold.fact_inventory_snapshot;")
            cur.execute("""
                INSERT INTO gold.fact_inventory_snapshot (
                    inventory_snapshot_id, date_key, snapshot_date, medicine_sk, warehouse_sk,
                    warehouse_lot_id, storage_zone_id, production_batch_id, batch_expiry_date,
                    days_to_expiry, available_quantity_packs, reserved_quantity_packs,
                    quarantine_quantity_packs, opening_quantity_packs, received_quantity_packs,
                    shipped_quantity_packs, expired_quantity_packs, damaged_quantity_packs,
                    closing_quantity_packs, stockout_flag, near_expiry_flag, fefo_compliance_flag,
                    expiry_bucket, at_risk_expiry_cogs_usd, allocated_bin_capacity_packs, bin_utilization_pct
                )
                SELECT
                    inventory_snapshot_id, date_key, snapshot_date, medicine_sk, warehouse_sk,
                    warehouse_lot_id, storage_zone_id, production_batch_id, batch_expiry_date,
                    days_to_expiry, available_quantity_packs, reserved_quantity_packs,
                    quarantine_quantity_packs, opening_quantity_packs, received_quantity_packs,
                    shipped_quantity_packs, expired_quantity_packs, damaged_quantity_packs,
                    closing_quantity_packs, stockout_flag, near_expiry_flag, fefo_compliance_flag,
                    expiry_bucket, at_risk_expiry_cogs_usd, allocated_bin_capacity_packs, bin_utilization_pct
                FROM gold.fact_inventory;
            """)
            # 3. Indexes on IRM Gold facts & aggregate
            cur.execute("CREATE INDEX IF NOT EXISTS idx_agg_health_date_wh ON gold.agg_inventory_daily_health (date_key, warehouse_sk, medicine_sk);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_ship_line_dates ON gold.fact_shipment_line (delivery_date_key, warehouse_sk, medicine_sk);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_mfg_batch_dates ON gold.fact_manufacturing_batch (order_date_key, medicine_sk, plant_sk);")
            cur.execute("ANALYZE gold.fact_inventory_snapshot;")
            cur.execute("ANALYZE gold.agg_inventory_daily_health;")
            cur.execute("""
                SELECT tableoid::regclass::text AS partition_name, COUNT(*)
                FROM gold.fact_inventory_snapshot
                GROUP BY 1 ORDER BY 1;
            """)
            parts = cur.fetchall()
            conn.commit()

    print("Partitioned snapshot gold.fact_inventory_snapshot refreshed:")
    for p_name, cnt in parts:
        print(f"  {p_name:42s}: {cnt:,} rows")

if __name__ == "__main__":
    refresh_partitions()
