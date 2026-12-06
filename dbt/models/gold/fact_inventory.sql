-- fact_inventory.sql (Conformed Periodic Snapshot Fact shared by SDI + IRM)
{{ config(materialized='table') }}

SELECT
    inv.inventory_snapshot_id,
    d.date_key,
    inv.snapshot_date,
    m.medicine_sk,
    w.warehouse_sk,
    inv.warehouse_lot_id,
    inv.storage_zone_id,
    inv.production_batch_id,
    inv.batch_expiry_date,
    inv.days_to_expiry,
    inv.available_quantity_packs,
    inv.reserved_quantity_packs,
    inv.opening_quantity_packs,
    inv.received_quantity_packs,
    inv.shipped_quantity_packs,
    inv.closing_quantity_packs,
    inv.stockout_flag,
    inv.near_expiry_flag,
    inv.fefo_compliance_flag,
    -- Phase 2 IRM Extensions
    inv.inbound_shipment_id,
    inv.inbound_shipment_line_number,
    inv.storage_condition,
    inv.inventory_status,
    inv.putaway_quantity_packs,
    inv.quarantine_quantity_packs,
    inv.picked_quantity_packs,
    inv.transfer_in_quantity_packs,
    inv.transfer_out_quantity_packs,
    inv.damaged_quantity_packs,
    inv.expired_quantity_packs,
    inv.adjustment_quantity_packs,
    inv.cycle_count_performed_flag,
    inv.cycle_count_variance_packs,
    inv.dock_to_stock_hours,
    inv.order_picking_accuracy_pct,
    inv.allocated_bin_capacity_packs,
    inv.warehouse_total_capacity_packs,
    inv.warehouse_activity_status,
    CASE
        WHEN inv.days_to_expiry <= 30 THEN 'Critical (<=30d)'
        WHEN inv.days_to_expiry <= 60 THEN 'Alert (31-60d)'
        WHEN inv.days_to_expiry <= 90 THEN 'Watch (61-90d)'
        ELSE 'Safe (>90d)'
    END AS expiry_bucket,
    ROUND(
        CASE
            WHEN inv.days_to_expiry <= 90 THEN inv.available_quantity_packs * m.unit_manufacturing_cost_usd
            ELSE 0
        END, 2
    ) AS at_risk_expiry_cogs_usd,
    ROUND(
        inv.closing_quantity_packs::NUMERIC / NULLIF(inv.allocated_bin_capacity_packs, 0) * 100, 2
    ) AS bin_utilization_pct
FROM {{ ref('silver_warehouse_inventory') }} inv
JOIN {{ ref('dim_date') }} d
  ON d.date_key = TO_CHAR(inv.snapshot_date, 'YYYYMMDD')::INT
JOIN {{ ref('dim_medicine') }} m
  ON inv.medicine_id = m.medicine_id
 AND inv.snapshot_date >= m.effective_start_date
 AND inv.snapshot_date < m.effective_end_date
JOIN {{ ref('dim_warehouse') }} w
  ON inv.warehouse_id = w.warehouse_id
