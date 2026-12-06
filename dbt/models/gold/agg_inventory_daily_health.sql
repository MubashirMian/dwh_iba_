-- agg_inventory_daily_health.sql (SKU x Warehouse x SnapshotDate Replenishment & Overstock Mart)
{{ config(materialized='table') }}

WITH zone_caps AS (
    SELECT
        date_key,
        snapshot_date,
        medicine_sk,
        warehouse_sk,
        storage_zone_id,
        MAX(allocated_bin_capacity_packs) AS zone_bin_capacity_packs
    FROM {{ ref('fact_inventory') }}
    GROUP BY 1, 2, 3, 4, 5
),
total_caps AS (
    SELECT
        date_key,
        medicine_sk,
        warehouse_sk,
        SUM(zone_bin_capacity_packs) AS allocated_bin_capacity_packs
    FROM zone_caps
    GROUP BY 1, 2, 3
),
daily_sku_wh AS (
    SELECT
        fi.date_key,
        fi.snapshot_date,
        fi.medicine_sk,
        m.medicine_id,
        fi.warehouse_sk,
        m.safety_stock_days,
        m.reorder_review_cycle_days,
        m.manufacturing_lead_time_days,
        m.unit_manufacturing_cost_usd,
        COUNT(*) AS active_lot_count,
        SUM(fi.available_quantity_packs) AS available_quantity_packs,
        SUM(fi.reserved_quantity_packs) AS reserved_quantity_packs,
        SUM(fi.quarantine_quantity_packs) AS quarantine_quantity_packs,
        SUM(fi.closing_quantity_packs) AS closing_quantity_packs,
        SUM(fi.shipped_quantity_packs) AS shipped_quantity_packs,
        SUM(fi.expired_quantity_packs) AS expired_quantity_packs,
        SUM(fi.damaged_quantity_packs) AS damaged_quantity_packs,
        SUM(fi.stockout_flag) AS stockout_lot_count,
        SUM(fi.fefo_compliance_flag) AS fefo_compliant_lot_count,
        SUM(CASE WHEN fi.days_to_expiry <= 30 THEN fi.available_quantity_packs ELSE 0 END) AS expiry_risk_le30d_packs,
        SUM(CASE WHEN fi.days_to_expiry BETWEEN 31 AND 60 THEN fi.available_quantity_packs ELSE 0 END) AS expiry_risk_31to60d_packs,
        SUM(CASE WHEN fi.days_to_expiry BETWEEN 61 AND 90 THEN fi.available_quantity_packs ELSE 0 END) AS expiry_risk_61to90d_packs,
        SUM(CASE WHEN fi.days_to_expiry > 90 THEN fi.available_quantity_packs ELSE 0 END) AS expiry_safe_gt90d_packs,
        MIN(fi.days_to_expiry) AS min_days_to_expiry,
        ROUND(AVG(fi.days_to_expiry), 1) AS avg_days_to_expiry
    FROM {{ ref('fact_inventory') }} fi
    JOIN {{ ref('dim_medicine') }} m
      ON fi.medicine_sk = m.medicine_sk
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9
),
with_velocity AS (
    SELECT
        d.*,
        c.allocated_bin_capacity_packs,
        ROUND(
            AVG(d.shipped_quantity_packs) OVER (
                PARTITION BY d.medicine_id, d.warehouse_sk
                ORDER BY d.snapshot_date
                RANGE BETWEEN INTERVAL '29 days' PRECEDING AND CURRENT ROW
            ), 2
        ) AS avg_daily_shipped_30d
    FROM daily_sku_wh d
    JOIN total_caps c
      ON d.date_key = c.date_key
     AND d.medicine_sk = c.medicine_sk
     AND d.warehouse_sk = c.warehouse_sk
)
SELECT
    (date_key::TEXT || '-' || warehouse_sk::TEXT || '-' || medicine_sk::TEXT) AS health_pk,
    date_key,
    snapshot_date,
    medicine_sk,
    warehouse_sk,
    active_lot_count,
    available_quantity_packs,
    reserved_quantity_packs,
    quarantine_quantity_packs,
    closing_quantity_packs,
    shipped_quantity_packs,
    expired_quantity_packs,
    damaged_quantity_packs,
    allocated_bin_capacity_packs,
    ROUND(closing_quantity_packs::NUMERIC / NULLIF(allocated_bin_capacity_packs, 0) * 100, 2) AS bin_utilization_pct,
    avg_daily_shipped_30d,
    safety_stock_days,
    CASE
        WHEN avg_daily_shipped_30d > 0 THEN ROUND(available_quantity_packs / avg_daily_shipped_30d, 1)
        ELSE NULL
    END AS days_of_cover,
    stockout_lot_count,
    fefo_compliant_lot_count,
    ROUND(fefo_compliant_lot_count::NUMERIC / NULLIF(active_lot_count, 0) * 100, 2) AS fefo_compliance_pct,
    expiry_risk_le30d_packs,
    expiry_risk_31to60d_packs,
    expiry_risk_61to90d_packs,
    expiry_safe_gt90d_packs,
    ROUND((expiry_risk_le30d_packs + expiry_risk_31to60d_packs + expiry_risk_61to90d_packs) * unit_manufacturing_cost_usd, 2) AS at_risk_90d_cogs_usd,
    ROUND(expiry_risk_le30d_packs * unit_manufacturing_cost_usd, 2) AS at_risk_30d_cogs_usd,
    ROUND(available_quantity_packs * unit_manufacturing_cost_usd, 2) AS on_hand_inventory_cogs_usd,
    min_days_to_expiry,
    avg_days_to_expiry,
    CASE
        WHEN stockout_lot_count > 0
          OR (avg_daily_shipped_30d > 0 AND (available_quantity_packs / avg_daily_shipped_30d) < safety_stock_days)
        THEN 1 ELSE 0
    END AS stockout_risk_flag,
    CASE
        WHEN (avg_daily_shipped_30d > 0 AND (available_quantity_packs / avg_daily_shipped_30d) > (2 * safety_stock_days) AND available_quantity_packs > 0)
          OR (closing_quantity_packs >= allocated_bin_capacity_packs * 0.85)
        THEN 1 ELSE 0
    END AS overstock_flag,
    CASE
        WHEN avg_daily_shipped_30d > 0
         AND (available_quantity_packs / avg_daily_shipped_30d) < (safety_stock_days + reorder_review_cycle_days)
        THEN GREATEST(0, ROUND(((safety_stock_days + reorder_review_cycle_days) * avg_daily_shipped_30d) - available_quantity_packs)::INT)
        ELSE 0
    END AS recommended_reorder_packs
FROM with_velocity
