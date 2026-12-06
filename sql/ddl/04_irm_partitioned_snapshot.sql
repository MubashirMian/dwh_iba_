-- 04_irm_partitioned_snapshot.sql
-- Declarative range partitioning of daily warehouse inventory snapshots by date_key (YYYYMMDD)

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot (
    inventory_snapshot_id TEXT NOT NULL,
    date_key INT NOT NULL,
    snapshot_date DATE NOT NULL,
    medicine_sk BIGINT NOT NULL,
    warehouse_sk BIGINT NOT NULL,
    warehouse_lot_id TEXT,
    storage_zone_id TEXT,
    production_batch_id TEXT,
    batch_expiry_date DATE,
    days_to_expiry INT,
    available_quantity_packs INT,
    reserved_quantity_packs INT,
    quarantine_quantity_packs INT,
    opening_quantity_packs INT,
    received_quantity_packs INT,
    shipped_quantity_packs INT,
    expired_quantity_packs INT,
    damaged_quantity_packs INT,
    closing_quantity_packs INT,
    stockout_flag INT,
    near_expiry_flag INT,
    fefo_compliance_flag INT,
    expiry_bucket TEXT,
    at_risk_expiry_cogs_usd NUMERIC(14, 2),
    allocated_bin_capacity_packs INT,
    bin_utilization_pct NUMERIC(8, 2),
    PRIMARY KEY (inventory_snapshot_id, date_key)
) PARTITION BY RANGE (date_key);

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot_2023
    PARTITION OF gold.fact_inventory_snapshot
    FOR VALUES FROM (20230101) TO (20240101);

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot_2024
    PARTITION OF gold.fact_inventory_snapshot
    FOR VALUES FROM (20240101) TO (20250101);

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot_2025
    PARTITION OF gold.fact_inventory_snapshot
    FOR VALUES FROM (20250101) TO (20260101);

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot_2026_01
    PARTITION OF gold.fact_inventory_snapshot
    FOR VALUES FROM (20260101) TO (20260201);

CREATE TABLE IF NOT EXISTS gold.fact_inventory_snapshot_2026_rest
    PARTITION OF gold.fact_inventory_snapshot
    FOR VALUES FROM (20260201) TO (20270101);

CREATE INDEX IF NOT EXISTS idx_inv_snap_part_wh_med
    ON gold.fact_inventory_snapshot (warehouse_sk, medicine_sk, date_key);
